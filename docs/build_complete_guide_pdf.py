"""Build the complete KisanCert review guide as a PDF.

This is the long-form companion to KisanCert_Explained.pdf. It assumes no prior
knowledge of the project, the law, the datasets, or the machine learning, and
covers every layer, every process, and every measured result.

Every figure in the guide is either a module-level constant below or is quoted
from a command whose output is pasted into the verification log. The commands
were run on 20 October 2026 against commit 740d32e.

Run:  python3 docs/build_complete_guide_pdf.py
"""
from __future__ import annotations

import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "KisanCert_Complete_Guide.pdf")

F = dict(
    tests=717, test_modules=14, test_functions=268,
    golden=22, real_cases=8, real_addressed=6, real_gaps=2,
    instruments=14, external_instruments=12, clause_ids=24, families=7,
    defects=19, corpus=5000, eval_corpus=1000,
    nss_households="58,035", ag_households="93.09 million",
    agcensus="146.45 million", smf_census="86.07", smf_corpus="87.95",
    access_low="28.0", moneylender_low="56.0", access_high="80.5",
    mean_loan="74,121", corpus_mean_loan="74,479",
    indebted="50.2", institutional="69.6",
    dev_access="0.94", dev_size="0.57",
    b2_ground="74.0", b2_binding="94.5", b1_binding="100.0",
    auc_german="0.82", auc_german_oof="0.65",
    clf_rank="31/35", clf_rank_pct="88.6",
    clf_acted="32/154", clf_acted_pct="20.8", clf_unsafe=0,
    tamper="100/100", boundaries="53/53", outcomes="13/13", repro="5/5",
    latency="5.4", p95="6.0", chain_ms=77,
    loc="10,738", languages=5, states=28,
    commit="740d32e", run_date="20 October 2026",
)

INK = colors.HexColor("#17171a")
INK2 = colors.HexColor("#4a4a52")
INK3 = colors.HexColor("#86868f")
RULE = colors.HexColor("#d8d8dc")
ACC = colors.HexColor("#1f3b73")
ACC2 = colors.HexColor("#2f5c9e")
BAND = colors.HexColor("#f3f3f0")
GOOD = colors.HexColor("#1d6b3f")
WARN = colors.HexColor("#8a5a12")
BAD = colors.HexColor("#a33227")

ss = getSampleStyleSheet()


def st(name, **kw):
    base = dict(fontName="Helvetica", fontSize=9.5, leading=14.0, textColor=INK,
                spaceAfter=7, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)


S = {
    "title":   st("title", fontName="Helvetica-Bold", fontSize=26, leading=30,
                  textColor=ACC, spaceAfter=4),
    "sub":     st("sub", fontSize=12.5, leading=17, textColor=INK2, spaceAfter=16),
    "kicker":  st("kicker", fontName="Helvetica-Bold", fontSize=8, leading=11,
                  textColor=ACC2, spaceAfter=4),
    "h1":      st("h1", fontName="Helvetica-Bold", fontSize=17, leading=21,
                  textColor=ACC, spaceBefore=16, spaceAfter=9),
    "h2":      st("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=15,
                  textColor=INK, spaceBefore=13, spaceAfter=5),
    "h3":      st("h3", fontName="Helvetica-Bold", fontSize=9.5, leading=13,
                  textColor=INK2, spaceBefore=9, spaceAfter=3),
    "body":    st("body"),
    "lead":    st("lead", fontSize=10.8, leading=16, textColor=INK2, spaceAfter=10),
    "small":   st("small", fontSize=8.8, leading=12.6, textColor=INK2),
    "bullet":  st("bullet", leftIndent=13, bulletIndent=3, spaceAfter=4),
    "quote":   st("quote", leftIndent=12, rightIndent=10, fontName="Helvetica-Oblique",
                  textColor=INK2, spaceBefore=5, spaceAfter=9),
    "code":    st("code", fontName="Courier", fontSize=7.9, leading=10.9,
                  textColor=INK, leftIndent=8, spaceBefore=3, spaceAfter=8),
    "cap":     st("cap", fontSize=8.3, leading=11.4, textColor=INK3, spaceAfter=11),
    "cell":    st("cell", fontSize=8.4, leading=11.5, spaceAfter=0),
    "cellb":   st("cellb", fontName="Helvetica-Bold", fontSize=8.4, leading=11.5,
                  spaceAfter=0),
    "cellm":   st("cellm", fontName="Courier", fontSize=7.8, leading=11.0, spaceAfter=0),
    "cellh":   st("cellh", fontName="Helvetica-Bold", fontSize=7.7, leading=10.3,
                  textColor=colors.white, spaceAfter=0),
}


def P(t, s="body"):
    return Paragraph(t, S[s])


def H1(n, title):
    return [Spacer(1, 3 * mm), P(f"{n} · {title}", "h1")]


def H2(t):
    return P(t, "h2")


def BULLETS(items):
    return [Paragraph(t, S["bullet"], bulletText="•") for t in items]


def NUMS(items):
    return [Paragraph(t, S["bullet"], bulletText=f"{i}.")
            for i, t in enumerate(items, 1)]


def CODE(lines):
    body = "<br/>".join(l.replace("&", "&amp;").replace(" ", "&nbsp;")
                         .replace("<", "&lt;").replace(">", "&gt;") for l in lines)
    tbl = Table([[Paragraph(body, S["code"])]], colWidths=[165 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BAND),
        ("BOX", (0, 0), (-1, -1), 0.4, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return [tbl, Spacer(1, 9)]


def TBL(rows, widths, mono_cols=(), bold_rows=(), tone=ACC):
    data = []
    for r, row in enumerate(rows):
        out = []
        for c, cell in enumerate(row):
            if r == 0:
                out.append(Paragraph(str(cell), S["cellh"]))
            elif c in mono_cols:
                out.append(Paragraph(str(cell), S["cellm"]))
            elif r in bold_rows:
                out.append(Paragraph(str(cell), S["cellb"]))
            else:
                out.append(Paragraph(str(cell), S["cell"]))
        data.append(out)
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), tone),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.35, RULE),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, tone),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fafafa")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5.5),
        ("TOPPADDING", (0, 0), (-1, -1), 4.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.6),
    ]))
    return [t, Spacer(1, 11)]


def CALLOUT(text, tone=ACC, bg="#f7f8fb"):
    t = Table([[Paragraph(text, S["body"])]], colWidths=[165 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, tone),
        ("LEFTPADDING", (0, 0), (-1, -1), 11), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return [t, Spacer(1, 11)]


def decorate(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.4)
    canvas.setFillColor(INK3)
    if doc.page > 1:
        canvas.drawString(22 * mm, 287 * mm,
                          "KisanCert — The Complete Guide")
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.4)
        canvas.line(22 * mm, 285 * mm, 188 * mm, 285 * mm)
        canvas.drawRightString(188 * mm, 14 * mm, str(doc.page))
        canvas.drawString(22 * mm, 14 * mm,
                          "Hariharan S · 22MIS0340 · SWE3004")
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(OUT, pagesize=A4,
                          leftMargin=22 * mm, rightMargin=22 * mm,
                          topMargin=24 * mm, bottomMargin=20 * mm,
                          title="KisanCert — The Complete Guide",
                          author="Hariharan S (22MIS0340)",
                          subject="Review and demonstration guide")
    frame = Frame(doc.leftMargin, doc.bottomMargin,
                  doc.width, doc.height, id="n")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=decorate)])
    doc.build(story())
    print(f"wrote {OUT}")


def story():
    s = []
    a = s.append
    ex = s.extend

    # ---------------------------------------------------------------- cover
    a(Spacer(1, 26 * mm))
    a(P("REVIEW AND DEMONSTRATION GUIDE", "kicker"))
    a(P("KisanCert", "title"))
    a(P("A neuro-symbolic entitlement-compliance auditor for "
        "priority-sector agricultural credit", "sub"))
    a(P("Everything needed to understand the project from zero: the problem, "
        "the law, the data, the model, all six layers, the evaluation, the "
        "limitations, and exactly what to run in the review.", "lead"))
    ex(TBL([
        ["Prepared by", "Hariharan S · 22MIS0340"],
        ["Course", "SWE3004 — Software Design and Development Project, VIT"],
        ["Version", f"1.0 · {F['run_date']} · commit {F['commit']}"],
        ["Maturity", "TRL 4 — validated in the laboratory"],
        ["Code base", f"{F['loc']} lines of Python and Prolog across 26 source modules"],
        ["Evidence", f"{F['tests']} passing tests, six evaluation tracks, "
                     f"{F['real_cases']} reconstructed real cases"],
    ], [32, 133]))
    a(Spacer(1, 6 * mm))
    ex(CALLOUT(
        "<b>What this document is.</b> A complete, self-contained explanation of "
        "KisanCert written for a reader who has never seen the repository, the "
        "KCC scheme, or a neuro-symbolic system. It is also a rehearsal script: "
        "section 16 is the demonstration, section 17 is the question bank, and "
        "section 19 is the evidence log. Every number quoted here was observed "
        "on a real run, not estimated.", ACC))
    a(Spacer(1, 4 * mm))
    a(P("The one-sentence version", "h3"))
    ex(CALLOUT(
        "When a bank refuses a farmer a loan, KisanCert checks whether the "
        "<b>reason the bank gave</b> was a reason the law actually allowed — "
        "using the law as it stood on the day of the decision — stops the refusal "
        "if it was not, and hands the farmer a signed document naming the rule "
        "that was broken.", GOOD, "#f4f8f5"))
    a(PageBreak())

    # -------------------------------------------------------------- contents
    a(P("Contents", "h1"))
    ex(TBL([
        ["§", "Section", "What it answers"],
        ["0", "How to use this guide", "Where do I start, and how do I check it?"],
        ["1", "The problem", "Why does this need to exist?"],
        ["2", "What the system does", "What are the inputs, outputs and guarantees?"],
        ["3", "Architecture", "How is it put together and why?"],
        ["4", "L1 · The neural layer", "How do the risk model and classifier work?"],
        ["5", "L2 · The symbolic layer", "How is the law encoded and dated?"],
        ["6", "L3 · The gate", "What happens when a refusal is unlawful?"],
        ["7", "L4 · The certificate", "How is a decision made portable and tamper-evident?"],
        ["8", "L5 · Verification", "What does a verifier actually check?"],
        ["9", "L6 · API and interfaces", "How do people and systems use it?"],
        ["10", "Datasets and resources", "What is real, what is modelled, and where is it from?"],
        ["11", "One application, end to end", "What happens to a single farmer?"],
        ["12", "Evaluation", "What was measured, and what do the numbers mean?"],
        ["13", "The eight real cases", "Does it address documented harms?"],
        ["14", "Defects and lessons", "What went wrong, and what was learned?"],
        ["15", "Honest limits", "What can it not do?"],
        ["16", "The demonstration", "Exactly what to run and say."],
        ["17", "Question bank", "What will a reviewer ask?"],
        ["18", "Code index and glossary", "Where is everything, and what does it mean?"],
        ["19", "Verification log", "What was run, and what did it print?"],
    ], [9, 52, 104]))
    a(Spacer(1, 4 * mm))
    a(P("A note on numbers", "h2"))
    a(P("Three counts are easy to confuse, so they are fixed here. The corpus "
        "contains <b>5,000</b> applications; the consistency evaluation samples "
        "<b>1,000</b> of them; the test suite collects <b>717</b> cases from "
        "<b>268</b> test functions in <b>14</b> modules. “14 measures at 100%” "
        "refers to the evaluation printout, not to 14 tests."))

    # ------------------------------------------------------------------- 0
    a(PageBreak())
    ex(H1("0", "How to use this guide"))
    a(P("This guide is written to be read in order, but it is organised so that "
        "three different readers can take three different routes.", "lead"))
    ex(TBL([
        ["Reader", "Read", "Time"],
        ["Reviewer deciding what the project is worth",
         "1, 2, 3, 6, 12, 13, 15", "45 min"],
        ["Presenter about to demonstrate it",
         "16, 17, then 1 and 13", "25 min"],
        ["Engineer reading the implementation",
         "3 to 11, 18, then the source files", "90 min"],
    ], [58, 77, 30]))
    a(P("Conventions", "h2"))
    ex(BULLETS([
        "All commands are run from the repository root. The path contains spaces, "
        "so quote it if you cd into it.",
        "“Rs” means Indian rupees. Amounts in the text use the Indian grouping "
        "(Rs 1,20,000), matching the certificates.",
        "L1 to L6 are the six layers of the system, introduced in section 3.",
        "Dates are ISO format (YYYY-MM-DD) everywhere the system accepts input. "
        "That is not a style preference; section 14 explains the defect that made "
        "it a requirement.",
        "A “ground” is the fact a refusal rests on, such as landholding or "
        "credit score. A “clause” is the provision that governs that ground.",
    ]))
    a(P("The 60-second version", "h2"))
    ex(NUMS([
        "The rules already protect tenant farmers, share croppers and small "
        "farmers. The gap is that no one checks whether a refusal obeyed them.",
        "KisanCert takes an application, the lender's decision and the reason "
        "recorded for it.",
        "It maps the reason to a fact, finds the provision in force on the "
        "decision date, and derives the lawful outcome in Prolog.",
        "If an entitled farmer was refused on a ground the law disallows, the "
        "gate stops the refusal and sends it to human review.",
        "Every outcome is written to a hash-chained, Ed25519-signed certificate "
        "that a farmer can carry and an officer can verify offline.",
        "The evaluation is six independent tracks, not one accuracy number: "
        "golden cases, corpus consistency, two fallback paths, tamper detection, "
        "temporal boundaries, calibration against published statistics, and "
        "reproducibility.",
        "It is honest about what it cannot do. Two of eight real reported cases, "
        "and one attack, are documented as gaps.",
    ]))
    a(P("How to check this document", "h2"))
    a(P("Every quantitative claim can be regenerated. The shortest path is:"))
    ex(CODE([
        "./demo.sh check",
        "python3 -m eval.evaluate",
        "python3 -m eval.real_cases",
        "python3 -m src.data.real_sources",
    ]))
    a(P("Expected: 717 passed and 1 skipped; six tracks with 14 measures at "
        "100%; 6 of 8 real cases addressed with 2 known gaps and 0 unexpected "
        "misses. The verification log in section 19 records the exact output "
        "observed for this edition.", "small"))

    # ------------------------------------------------------------------- 1
    a(PageBreak())
    ex(H1("1", "The problem"))
    a(P("Ramesh farms two acres in Bihar. The land is not in his name. He is a "
        "<b>tenant farmer</b>, cultivating land he leases from someone else. He "
        "applies for a Rs 1,20,000 crop loan under the Kisan Credit Card scheme. "
        "The bank refuses him. The reason recorded is <b>“no land title”</b>.", "lead"))
    a(P("The Reserve Bank's Master Circular on the KCC scheme, at paragraph 4, "
        "says in plain words who the scheme covers:"))
    a(P("“Farmers — individual/joint borrowers who are owner cultivators; "
        "<b>Tenant farmers, oral lessees and share croppers</b>; Self Help Groups "
        "or Joint Liability Groups of farmers including tenant farmers, share "
        "croppers etc.”", "quote"))
    a(P("The reason the bank gave is therefore a reason the rules were written to "
        "remove. Ramesh is still refused, because no one checks. He does not know "
        "the circular exists, the branch has no incentive to mention it, and the "
        "refusal leaves no record anyone can audit."))
    a(P("Why this is a systems problem, not a bad-apple problem", "h2"))
    a(P("Three things are true at once, and each is a design failure:"))
    ex(NUMS([
        "<b>The information is asymmetric.</b> The bank knows the rule and the "
        "farmer does not. Advice reaches him after the decision, if at all.",
        "<b>There is no verification step.</b> The refusal is recorded as a "
        "reason code or a sentence. Nothing tests that reason against the "
        "instrument that governs it.",
        "<b>There is no portable evidence.</b> Even when a refusal is unlawful, "
        "the farmer has no document an officer can check, and the bank's own "
        "record is the only record.",
    ]))
    a(P("The evidence that the harm is real", "h2"))
    a(P("The NSS 77th round is a Government of India survey of "
        f"<b>{F['nss_households']} rural households</b>, conducted in 2019 and "
        "published in 2021. It asks, among other things, where rural households "
        "actually borrow. The answer tracks landholding almost perfectly."))
    ex(TBL([
        ["Land possessed", "Share of credit from banks and co-operatives",
         "Share from moneylenders"],
        ["Under 0.01 ha", f"<b>{F['access_low']}%</b>", f"<b>{F['moneylender_low']}%</b>"],
        ["0.01 to 0.40 ha", "62.5%", "21.1%"],
        ["0.40 to 1.00 ha", "64.0%", "22.9%"],
        ["1.01 to 2.00 ha", "70.8%", "20.3%"],
        ["2.01 to 4.00 ha", "73.0%", "19.9%"],
        ["4.01 to 10.00 ha", f"<b>{F['access_high']}%</b>", "14.4%"],
        ["All sizes", f"{F['institutional']}%", "30.7%"],
    ], [38, 68, 59]))
    a(P("The gap between the smallest and the largest landholding is 52.5 "
        "percentage points, and it runs in the opposite direction to the RBI's "
        "own priority-sector target, which requires 10% of bank credit to go to "
        "small and marginal farmers. The households with the least land pay the "
        "most for credit.", "small"))
    a(P("Why the existing machinery does not close it", "h2"))
    ex(BULLETS([
        "<b>Grievance forums act after the harm.</b> The RBI Ombudsman can "
        "consider a complaint, but the farmer must first know a rule was broken. "
        "The Ombudsman also does not review a bank's commercial judgment.",
        "<b>Supervisory audit is sampled.</b> Inspections look at portfolios and "
        "processes, not at the reason recorded on one refusal.",
        "<b>Codes of conduct are voluntary.</b> A bank can comply on paper while "
        "the branch records a reason no provision allows.",
        "<b>Adverse-action notices state a reason but do not test it.</b> The "
        "notice is the bank's own account of its decision.",
    ]))
    a(P("The design claim", "h2"))
    ex(CALLOUT(
        "<b>Do not try to predict the right decision. Test the stated reason "
        "against the law in force on the day.</b> That reframes the problem from "
        "a prediction problem — which needs data nobody will release — into a "
        "compliance problem, which needs the published instruments and the "
        "lender's own words. It also makes the system's output auditable: every "
        "conclusion names a clause, a citation and a date.", ACC))
    a(P("The claim is deliberately narrow. KisanCert does not decide whether a "
        "farmer should get credit. It decides whether the reason given for a "
        "refusal was a lawful one, and it records breaches that sit alongside an "
        "approval. That narrowness is what makes the answer checkable."))

    # ------------------------------------------------------------------- 2
    a(PageBreak())
    ex(H1("2", "What the system does"))
    a(P("KisanCert is a pipeline with a legal memory and a cryptographic exit. "
        "One call takes an application and a lender decision; one call returns an "
        "audit result; one more call turns that result into a certificate.", "lead"))
    a(P("Inputs", "h2"))
    ex(TBL([
        ["Input", "Example", "Why it is needed"],
        ["Application facts", "occupation, farmer category, land, crop, loan, "
         "income, existing EMI, credit score, prior default, state",
         "The facts the rule base reasons over."],
        ["Lender decision", "approve or deny", "The outcome being audited."],
        ["Recorded reason", "no_land_title, or a sentence in the lender's words",
         "The ground the audit tests. This is the most important input."],
        ["Decision date", "2026-09-01", "Selects the law in force that day."],
        ["Collateral and rate", "collateral_demanded=1, rate_charged=9.5",
         "Detects breaches that survive an approval."],
    ], [30, 74, 61]))
    a(P("Outputs", "h2"))
    ex(TBL([
        ["Output", "Values", "Meaning"],
        ["final_decision", "approve · deny · mandatory_review",
         "What the lender may issue after the gate."],
        ["gated", "true or false", "True when an unlawful refusal was stopped."],
        ["controlling_clause", "KCC-MC/4", "The provision that decides the matter."],
        ["citation and date", "RBI/2018-19/10, 2018-07-04",
         "The instrument a reader can look up."],
        ["violations", "list of clauses",
         "Every breach found, including ones beside an approval."],
        ["ground_source", "recorded · classified · model_attribution · none",
         "How much the legal conclusion can be trusted."],
        ["certificate", "signed JSON record", "Portable, offline-verifiable evidence."],
    ], [30, 56, 79]))
    a(P("The six layers", "h2"))
    ex(TBL([
        ["Layer", "Name", "Question it answers", "Where"],
        ["L1", "Neural", "What is the risk, and what ground does this refusal rest on?",
         "src/model/, src/pipeline.py"],
        ["L2", "Symbolic", "Given these facts and this date, what does the law require?",
         "src/rules/"],
        ["L3", "Gate", "May this refusal be issued, or must it stop?",
         "src/gate/gating.py"],
        ["L4", "Certificate", "How is the outcome recorded so it cannot be quietly changed?",
         "src/cert/certificate.py"],
        ["L5", "Verification", "How does a third party check the record?",
         "src/cert/verify.py"],
        ["L6", "Interfaces", "How do a caseworker and a farmer use it?",
         "src/api/"],
    ], [12, 28, 93, 32]))
    a(P("The decisions the system can reach", "h2"))
    ex(TBL([
        ["Outcome", "When", "What the farmer is told"],
        ["approve", "The lender approved, or the refusal was lawful",
         "The decision stands; any separate breaches are listed."],
        ["deny", "The refusal rests on a ground the law permits",
         "The refusal stands. A reason is not unlawful merely because it is harsh."],
        ["mandatory_review", "An entitled farmer was refused on an impermissible ground",
         "The refusal is blocked and escalated to a person."],
    ], [34, 66, 65]))
    a(P("Three guarantees", "h2"))
    ex(NUMS([
        "<b>Temporal correctness.</b> A decision is judged against the instruments "
        "in force on its own date, not today's. The registry carries validity "
        "windows, and the engine refuses to borrow a rule it cannot date.",
        "<b>One-directional enforcement.</b> The gate can stop a refusal. It can "
        "never create one, and it never worsens an approval.",
        "<b>Offline verifiability.</b> A certificate can be checked with the "
        "certificate, a 32-byte public key, and no network, model, database or "
        "rule base.",
    ]))
    a(P("What it is not", "h2"))
    ex(BULLETS([
        "It is not a credit-scoring system. The bundled risk model stands in for "
        "a lender's engine so the audit can be demonstrated; it is the thing "
        "being audited, not the contribution.",
        "It is not a chatbot or a legal adviser. It produces a clause-bound "
        "finding, not an opinion.",
        "It is not a court. It escalates to human review and names a forum; it "
        "does not overturn a decision by itself.",
        "It is not a production banking system. Authentication is optional, the "
        "ledger is a single SQLite file, and the evidence is laboratory evidence.",
    ]))

    # ------------------------------------------------------------------- 3
    a(PageBreak())
    ex(H1("3", "Architecture"))
    a(P("The architecture is a straight line with one branch. Facts and a lender "
        "decision enter; the neural layer proposes a ground where the lender did "
        "not record one; the symbolic layer decides; the gate enforces; the "
        "certificate records; verification is independent of all of it.", "lead"))
    ex(CODE([
        "  application facts             lender decision + reason + date",
        "    occupation, land,                   approve / deny,",
        "    loan, score, state                  reason code, date",
        "           |                                     |",
        "           v                                     v",
        "  +------------------+                 +-------------------+",
        "  | L1  neural       |                 | ground resolution |",
        "  |  risk model      |                 |  1 recorded code  |",
        "  |  XGBoost + SHAP  |                 |  2 text classifier|",
        "  |  text classifier |                 |  3 model attrib.  |",
        "  +--------+---------+                 +---------+---------+",
        "           |                                     |",
        "           +------------------+------------------+",
        "                              |",
        "                              v",
        "  +-------------------------------------------------------+",
        "  | L2  symbolic engine                                   |",
        "  |  facts -> derived predicates -> lawful outcome        |",
        "  |  SWI-Prolog + instrument registry with date windows   |",
        "  +--------------------------+----------------------------+",
        "                             |",
        "                             v",
        "  +-------------------------------------------------------+",
        "  | L3  gate: block an unlawful refusal; never create one |",
        "  +--------------------------+----------------------------+",
        "                             |",
        "                             v",
        "  +-------------------------------------------------------+",
        "  | L4  certificate: canonical JSON, SHA-256 hash chain,  |",
        "  |  Ed25519 signature, dated key registry                |",
        "  +--------------------------+----------------------------+",
        "                             |",
        "             +----------------+--------------+",
        "             |                               |",
        "             v                               v",
        "  +----------------------+        +----------------------+",
        "  | L5  verify (offline) |        | L6  API, console,    |",
        "  |  cert + public key   |        |  farmer page, QR     |",
        "  +----------------------+        +----------------------+",
    ]))
    a(P("The request lifecycle", "h2"))
    ex(NUMS([
        "The API validates the application with Pydantic bounds and rate-limits "
        "the caller.",
        "The risk model scores the application and computes its top positive "
        "SHAP feature.",
        "Ground resolution prefers the lender's recorded code, then the text "
        "classifier above its floor, then model attribution if the lender "
        "recorded nothing.",
        "The symbolic engine asserts the facts, converts acres to hectares, "
        "computes debt-to-income, and queries the rule base with the decision date.",
        "It derives eligibility, scheme status, PSL entitlement, small/marginal "
        "status, collateral-free status and subvention eligibility.",
        "It resolves the controlling clause, the citation, the instrument's "
        "authority weight and its source status.",
        "It collects every violation, not only the one behind the refusal.",
        "The gate compares the lender's decision with the lawful outcome and "
        "enforces only in the refusal direction.",
        "The certificate authority canonicalises the result, hashes it, links it "
        "to the previous record, signs it with Ed25519 and appends it to SQLite.",
        "The API returns the audit result, the certificate and the redressal "
        "channel; the console renders panels and the farmer page renders a "
        "translated explanation.",
    ]))
    a(P("Module map", "h2"))
    ex(TBL([
        ["File", "Lines", "Responsibility"],
        ["src/pipeline.py", "534", "Orchestration, ground resolution, ground-support check, clause detail"],
        ["src/rules/kcc_psl.pl", "648", "Instruments, validity windows, predicates, clause metadata"],
        ["src/rules/engine.py", "468", "pyswip bridge, fact lifecycle, queries, typed errors"],
        ["src/gate/gating.py", "105", "Enforcement direction and redressal mapping"],
        ["src/cert/certificate.py", "386", "Canonical form, hash chain, key registry, signing"],
        ["src/cert/verify.py", "468", "Signature, registry-aware and whole-chain verification"],
        ["src/model/train.py", "245", "Risk model training, SHAP, German Credit benchmark"],
        ["src/model/reason_classifier.py", "234", "TF-IDF + logistic regression, confidence floor"],
        ["src/model/train_reason_classifier.py", "493", "Floor selection, stratified evaluation"],
        ["src/data/augment.py", "654", "Corpus generation calibrated to NSS and Census"],
        ["src/data/extract_real.py", "373", "Parse published PDFs into CSV, with assertions"],
        ["src/data/real_sources.py", "312", "Source constants and calibration report"],
        ["src/api/main.py", "341", "Endpoints, startup, error handlers"],
        ["src/api/security.py", "184", "API keys, rate limiting, append-only audit log"],
        ["src/api/explanations.py", "560", "Plain-language outcomes in five languages"],
        ["eval/evaluate.py", "585", "Six evaluation tracks"],
        ["eval/golden_cases.py", "423", "22 hand-written independent cases"],
        ["eval/real_cases.py", "209", "Eight reconstructed reported incidents"],
    ], [47, 13, 105], mono_cols=(0,)))
    a(P("Why these technologies", "h2"))
    ex(BULLETS([
        "<b>SWI-Prolog</b> for the legal layer, because the output has to be a "
        "derivation with a clause, not a probability. Rules are facts with "
        "validity windows, and the engine can explain which rule fired.",
        "<b>Python</b> for the neural layer and the API, because XGBoost, SHAP, "
        "scikit-learn and FastAPI are mature and inspectable.",
        "<b>SQLite</b> for the ledger, because a certificate ledger should be a "
        "single portable file with transactional appends, not a service.",
        "<b>Ed25519</b> because signatures are 64 bytes, verification is fast, "
        "and the public key is small enough to print or pin.",
    ]))
    a(P("The contract between layers", "h2"))
    a(P("The layers do not share mutable state. L1 produces a ground and a "
        "probability. L2 produces an AuditResult with facts, predicates, "
        "violations, citation and date. L3 produces a final decision and a "
        "rationale. L4 consumes only the audit result's serialisable fields. "
        "That contract is why the certificate can be verified without any of the "
        "code that produced it."))

    # ------------------------------------------------------------------- 4
    a(PageBreak())
    ex(H1("4", "L1 · The neural layer"))
    a(P("There are two models, and they do different jobs. Confusing them is the "
        "most common misunderstanding of the project, so they are separated "
        "here.", "lead"))
    ex(TBL([
        ["Model", "Job", "What it is", "Its output is"],
        ["Risk model", "Stand in for the lender's engine",
         "XGBoost on 12 application features", "A probability and a top driver"],
        ["Reason classifier", "Read a ground from free text",
         "TF-IDF character n-grams + logistic regression", "A ground, or an abstention"],
    ], [30, 45, 55, 35]))
    a(P("The risk model", "h2"))
    a(P("The risk model exists so the audit can be demonstrated on a decision. In "
        "a deployment the lender supplies the decision and its reason code; in "
        "the demo, the bundled model can supply both. It is trained on the "
        "synthetic corpus using only legitimate risk features — never the PSL "
        "status, never the ground-truth clause, never the generator's answer."))
    ex(TBL([
        ["Property", "Value"],
        ["Algorithm", "Gradient-boosted trees (XGBoost)"],
        ["Features", "landholding, income, existing EMI, loan amount, credit score, "
                     "prior default, KCC registration, occupation, farmer category, "
                     "activity, crop, state"],
        ["Target", "Repayment difficulty in the generator (a modelled label)"],
        ["Output", "P(default), threshold 0.5, plus SHAP contributions"],
        ["In-domain AUC", f"{F['auc_german_oof']} — self-consistency, not validation"],
        ["External AUC", f"{F['auc_german']} on one split; about 0.78 mean over 100 splits"],
        ["External accuracy", "0.812 on the held-out 250 rows"],
    ], [36, 129]))
    a(P("The external benchmark is the UCI Statlog German Credit dataset: 1,000 "
        "real repayment outcomes, 750 training rows and 250 held-out rows. It is "
        "the only place in the project where the model meets a label it did not "
        "generate. The 0.82 figure is one split; the honest summary is “about "
        "0.78 over a hundred random splits, 0.82 on one”. It is evidence that the "
        "model is a plausible stand-in, not evidence that it is a good credit "
        "model for India.", "small"))
    a(P("Attribution, and why it is only a convenience", "h2"))
    a(P("SHAP gives each feature a signed contribution to the score. The largest "
        "positive contribution is treated as the model's implied reason for the "
        "decision, and the feature is mapped to a legal ground. On the evaluation "
        "corpus this names the ground the lender recorded <b>74.0%</b> of the "
        "time (248 of 335 refusals). That is an <b>upper bound</b>, because in "
        "the corpus the recorded reason is itself a function of the same features "
        "the model sees. A real lender's adverse-action code comes from its own "
        "policy, and would agree less often."))
    ex(CALLOUT(
        "Any outcome derived from model attribution is marked "
        "<b>ground_inferred = true</b> on the certificate. The system does not "
        "pretend that a guess is a recorded fact.", WARN, "#fbf7ef"))
    a(P("The reason classifier", "h2"))
    a(P("Real banks do not always write a tidy code. They write a sentence: "
        "“Applicant could not furnish land ownership documents.” An exact-string "
        "map with sixteen codes does not match that sentence, and before the "
        "classifier existed the reason fell straight through, no rule tested it, "
        "and the farmer silently lost the protection the system exists to give."))
    ex(TBL([
        ["Property", "Value"],
        ["Input", "The lender's free-text reason"],
        ["Features", "TF-IDF, character n-grams of 2 to 5, word-boundary aware"],
        ["Model", "Logistic regression, C = 100, class-balanced"],
        ["Classes", "landholding · credit_score · other"],
        ["Action", "Only landholding and credit_score can become a ground; other abstains"],
        ["Confidence floor", "0.99, selected from held-out data"],
        ["Ordering", "Runs only after the exact-code lookup fails"],
        ["Certificate marking", "Always ground_inferred = true"],
    ], [36, 129]))
    a(P("Why the floor is 0.99, and what it costs", "h2"))
    a(P("The floor is chosen from out-of-fold probabilities under two views: "
        "leave-one-group-out, and repeated held-out splits. The rule is that the "
        "floor must produce <b>zero unsafe decisions on every view</b>; the "
        "chosen floor is the lowest one that does. It started at 0.93 and rose to "
        "0.99 after 35 real phrasings — harvested from named institutional and "
        "press sources and machine-checked to appear verbatim on the page — were "
        "added. Nothing lower stayed safe."))
    ex(TBL([
        ["Measured result", "Value", "What it means"],
        ["Correct ground ranked first", f"{F['clf_rank']} ({F['clf_rank_pct']}%)",
         "On 35 fetched real phrasings; 95% CI 0.74 to 0.955."],
        ["Unsafe decisions at the floor", f"{F['clf_unsafe']}",
         "No case where it acted and was wrong."],
        ["Actionable rows covered", f"{F['clf_acted']} ({F['clf_acted_pct']}%)",
         "On 154 group-held-out actionable rows."],
        ["On the fetched real text", "2 of 35, about 1 in 17",
         "It is safe and nearly silent."],
        ["Example: “patta not available”", "landholding at 0.9866, floor 0.99",
         "Correct ranking, still abstains. The floor is not tuned to look good."],
    ], [45, 45, 75]))
    a(P("The honest reading is that the classifier closes a real gap but is not "
        "yet useful enough to rely on. It ranks the right ground often; it is "
        "confident enough to act rarely. Both facts are in the committed "
        "evaluation, and neither is hidden.", "small"))
    a(P("How a ground is chosen", "h2"))
    ex(TBL([
        ["Priority", "Source", "Used when", "Marked"],
        ["1", "recorded_reason_code", "The code is in the map or the fact vocabulary",
         "Not inferred — the lender's own words"],
        ["2", "classified_from_text", "No code matched, and the classifier clears 0.99",
         "Inferred"],
        ["3", "model_attribution", "No reason recorded at all", "Inferred"],
        ["—", "none", "Nothing to test", "No ground on the certificate"],
    ], [16, 40, 65, 44]))
    a(P("Abstention never falls through to model attribution when the lender did "
        "record a reason. The system treats “the lender wrote something we cannot "
        "read” differently from “the lender wrote nothing”. In the first case the "
        "text passes through unchanged and the refusal stands; in the second, the "
        "model may supply a ground and the certificate says so."))
    a(P("Checking the ground against the file", "h2"))
    a(P("The pipeline also asks a narrower question: does the application's own "
        "data contradict the recorded ground? Four grounds are testable — prior "
        "default, credit score, existing EMI and income. A credit-score ground on "
        "a score at or above the lender's own 600 cutoff is flagged; an "
        "obligations ground on a debt-to-income ratio at or below 0.60 is flagged. "
        "The result is recorded as <b>ground_supported</b> and a note."))
    a(P("Most grounds are not testable, and the certificate says so rather than "
        "inventing a verdict. In the flagship case, <b>ground_supported is "
        "null</b> with the note “the ground 'landholding' is not one the "
        "application data can test”. That is deliberate: the legal conclusion "
        "rests on para 4 covering landless categories, not on proving that the "
        "land title was absent. A flag is not a finding of bad faith, and it does "
        "not touch the gate."))
    a(P("What “neuro-symbolic” means here", "h2"))
    a(P("The neural part does the two jobs neural networks are good at: scoring "
        "risk from noisy features, and reading a category out of unstructured "
        "text. The symbolic part does the job rules are good at: deciding what "
        "follows from a set of facts under a dated instrument, and explaining "
        "which clause did it. The neural layer never overrides the symbolic "
        "conclusion. It supplies an input, and the certificate records how "
        "reliable that input is."))

    # ------------------------------------------------------------------- 5
    a(PageBreak())
    ex(H1("5", "L2 · The symbolic layer"))
    a(P("The legal layer is a Prolog program with a temporal registry. It is not "
        "a pile of if-statements, because the requirement is not only to decide "
        "correctly but to say which instrument, which paragraph and which date "
        "produced the decision.", "lead"))
    a(P("The fact vocabulary", "h2"))
    a(P("Seventeen facts are asserted before a query. They are a closed "
        "vocabulary: an unknown predicate or an invalid value is rejected rather "
        "than silently ignored."))
    ex(CODE([
        "occupation            farmer | non_farmer",
        "farmer_category       owner_cultivator | tenant_farmer | oral_lessee |",
        "                      share_cropper | shg_member | jlg_member | none",
        "kcc_registered        0 | 1",
        "crop                  paddy | wheat | maize | cotton | sugarcane | ...",
        "activity              crop_production | animal_husbandry | allied | fisheries",
        "landholding           hectares (converted from acres, 4 decimal places)",
        "loan_amount           rupees",
        "credit_score          0 to 1000",
        "prior_default         0 | 1",
        "dti                   (existing EMI * 12 + 10% of loan) / annual income",
        "bank_decision         approve | deny",
        "deny_driver           the ground the refusal rests on",
        "collateral_demanded   0 | 1",
        "rate_charged          percent per annum",
        "repaid_on_time        0 | 1",
        "state                 one of 28 states",
        "decision_date         ISO date",
    ]))
    a(P("Derived predicates and rule families", "h2"))
    a(P("The engine derives intermediate legal conclusions, not just a verdict. "
        "Each family is a question with its own instrument lineage."))
    ex(TBL([
        ["Family", "Question", "Modern authority"],
        ["kcc_eligibility", "Is this applicant a category para 4 covers?",
         "KCC-MC/4; KCC-D26/eligibility"],
        ["psl_farm_credit", "Is this loan priority-sector farm credit?",
         "PSL-25/9.1(A)(v)"],
        ["psl_smf", "Is the borrower small or marginal?", "PSL-25/9.4"],
        ["collateral_free", "Is the loan below the collateral-free ceiling?",
         "COLL-24/collateral-free-limit"],
        ["collateral_breach", "Was security taken when it should not have been?",
         "COLL-24/collateral-demand"],
        ["subvention", "Is the loan eligible for the concessional rate?",
         "MISS-2526/subvention-rate"],
        ["rate_breach", "Was interest charged above the concessional rate?",
         "MISS-2526/rate-overcharge"],
    ], [34, 73, 58]))
    a(P("The registry", "h2"))
    a(P("Fourteen entries, twelve of them external instruments and two internal "
        "stand-ins. Each carries a validity window, a legal weight and a source "
        "status."))
    ex(TBL([
        ["Tag", "Instrument", "In force", "Weight"],
        ["KCC-MC", "Master Circular, RBI/2018-19/10", "2018-07-04 to 2027-01-01", "binding"],
        ["KCC-D26", "KCC Directions 2026, RBI/FIDD/2026-27/402", "2027-01-01 onward", "binding"],
        ["COLL-10", "Waiver of margin/security, RPCD.PLFS.BC.No.85", "2010-06-18 to 2019-02-07", "binding"],
        ["COLL-19", "Collateral-free loans, RBI/2018-19/118", "2019-02-07 to 2025-01-01", "binding"],
        ["COLL-24", "Collateral-free loans, RBI/2024-2025/96", "2025-01-01 onward", "binding"],
        ["PSL-16", "PSL Master Direction, 2016", "2016-07-07 to 2020-09-04", "binding"],
        ["PSL-20", "PSL Directions, 2020", "2020-09-04 to 2025-04-01", "binding"],
        ["PSL-25", "PSL Directions, 2025, RBI/FIDD/2024-25/128", "2025-04-01 onward", "binding"],
        ["MISS-2425", "Interest subvention, FY 2024-25", "2024-04-01 to 2025-04-01", "binding"],
        ["MISS-2526", "Interest subvention, FY 2025-26", "2025-04-01 onward", "binding"],
        ["KA-ADV", "Karnataka direction on credit scores", "2020 onward", "state_advisory"],
        ["MH-ADV", "Maharashtra direction on CIBIL", "2024-06-25 onward", "state_advisory"],
        ["REGISTRY", "No instrument in force for this family", "always", "none"],
        ["LENDER", "Lender credit policy", "always", "lender_policy"],
    ], [20, 88, 42, 26], mono_cols=(0,)))
    a(P("The REGISTRY and LENDER entries are not instruments. They exist so that "
        "every outcome resolves to a named basis instead of silently borrowing a "
        "provision that did not govern the date. A decision with no instrument in "
        "force says exactly that, and is marked out_of_registry_range.", "small"))
    a(P("Temporal semantics", "h2"))
    a(P("Every query is parameterised by the decision date. A clause is in force "
        "only if its instrument's window contains that date. This produces the "
        "most distinctive behaviour in the project: the same facts can yield a "
        "different outcome on two dates, because the registry's content differs."))
    ex(TBL([
        ["Same tenant farmer, same refusal", "2018-01-01", "2026-09-01"],
        ["Outcome in the registry's terms", "<b>deny</b>", "<b>mandatory_review</b>"],
        ["Controlling clause", "PSL-16/farm-credit", "KCC-MC/4"],
        ["Collateral-free", "false", "true"],
        ["Breaches", "none", "KCC-MC/4"],
    ], [78, 40, 47]))
    a(P("This table is a statement about the registry, not about the law. An "
        "earlier Master Circular (RBI/2017-18/4, July 2017) carried the same "
        "paragraph 4 and is simply not encoded. The system says the registry "
        "holds no KCC eligibility rule on that date; it does not claim the "
        "protection did not exist. Extending the registry backwards is a data "
        "entry, not a code change.", "small"))
    a(P("A genuine change in the law is the collateral-free ceiling: Rs 1,60,000 "
        "until 31 December 2024, Rs 2,00,000 from 1 January 2025. The same "
        "Rs 1,80,000 loan with security taken is lawful in June 2024 and a breach "
        "after the change. That is tested directly."))
    a(P("Provenance: were the rules actually read?", "h2"))
    a(P("Yes, and the check is published. docs/RULE_PROVENANCE.md compares every "
        "substantive rule and constant with the published text, line by line. "
        "The result was <b>23 of 25 exact</b>; two did not match and were "
        "corrected, with regression tests."))
    ex(BULLETS([
        "Para 4 eligibility: every encoded category matches the published list, "
        "including tenant farmers, oral lessees and share croppers.",
        "PSL 2025 para 9.1(A)(v): KCC loans are farm credit; there is no "
        "per-borrower ceiling in 9.1(A).",
        "PSL 2025 para 9.4: the small/marginal thresholds are 1 ha and 2 ha; the "
        "landless categories are subject to the same ceiling.",
        "The collateral ceilings and their dates match the notifications.",
        "Where a paragraph number could not be verified, the clause id says so "
        "and source_status records date_approximate or out_of_registry_range. "
        "It is never invented.",
    ]))
    a(P("Engine mechanics", "h2"))
    a(P("src/rules/engine.py embeds SWI-Prolog through pyswip. For each audit it "
        "retracts the previous application's facts, asserts the new ones, loads "
        "the rule file, and runs the queries. Facts are not allowed to leak "
        "between evaluations; a concurrency test covers the behaviour. Invalid "
        "values raise typed exceptions — InvalidDecisionDate, InvalidFactValue — "
        "which the API turns into a 400 with a specific message rather than a "
        "generic failure."))
    a(P("Clause detail", "h2"))
    a(P("A clause id alone is not enough for a certificate. The result carries a "
        "predicate, the observed value, the threshold and the margin. For "
        "example, a collateral breach records the ceiling that governed the date "
        "and the amount that exceeded it. Where no predicate-level detail is "
        "recorded, the certificate says “no predicate-level detail is recorded” "
        "rather than falling back to a credit-score test. That fallback existed "
        "once and put a test on a certificate that was never applied."))
    a(P("Coverage boundary", "h2"))
    ex(BULLETS([
        "The scheme dates to 1998; the registry begins with the instruments that "
        "could be verified. Earlier circulars are not encoded.",
        "The 2026 KCC Directions are in the registry with an effective date of "
        "1 January 2027, so the Master Circular continues to govern 2026 decisions.",
        "Two state advisories are encoded (Karnataka and Maharashtra). Tamil Nadu "
        "has no equivalent standing direction, and the system does not invent one.",
        "SHG/JLG and FPO categories beyond the eligibility clause, and several "
        "allied-activity limits, are out of scope or explicitly marked not encoded.",
    ]))

    # ------------------------------------------------------------------- 6
    a(PageBreak())
    ex(H1("6", "L3 · The gate"))
    a(P("The gate is 105 lines and it is the moral centre of the system. Its rule "
        "is simple: enforce the lawful outcome only where the lender refused, and "
        "only where the refusal was unlawful.", "lead"))
    ex(TBL([
        ["Lender decision", "Refusal unlawful?", "Final decision", "Gated"],
        ["deny", "yes", "mandatory_review", "true"],
        ["deny", "no", "deny", "false"],
        ["approve", "yes (breach beside approval)", "approve", "false"],
        ["approve", "no", "approve", "false"],
    ], [38, 57, 45, 25]))
    a(P("Why it is one-directional", "h2"))
    a(P("An earlier version set the enforced outcome to the lawful outcome "
        "unconditionally. Where a lender had approved a loan and a prudential "
        "ground happened to hold, the auditor converted that approval into a "
        "refusal. That is wrong twice over: a lender may lend to whom it chooses, "
        "and a prudential ground permits a refusal without ever requiring one. A "
        "compliance auditor that can worsen an applicant's outcome is not a "
        "compliance auditor.", "small"))
    a(P("What happens to a blocked refusal", "h2"))
    a(P("The refusal is not silently reversed. The final decision becomes "
        "<b>mandatory_review</b>, the rationale names the clause, and the "
        "certificate carries a redressal channel. A person decides what happens "
        "next. The system's contribution is that the refusal cannot be issued "
        "without someone seeing that its stated ground was impermissible."))
    a(P("The redressal channel is named, never promised. The mapping depends on "
        "the clause: KCC and PSL matters point to the RBI Ombudsman and the "
        "District Level Consultative Committee; collateral matters add the NABARD "
        "grievance cell; rate matters add the lending bank's nodal officer. The "
        "Ombudsman is named under the Reserve Bank - Integrated Ombudsman Scheme, "
        "2026, which replaced the 2021 scheme on 1 July 2026. The certificate "
        "does not claim the Ombudsman will overturn anything: clause 10(2)(a) of "
        "the scheme excludes complaints about a bank's commercial judgment."))
    a(P("Breaches beside an approval", "h2"))
    a(P("If a loan is approved but security was demanded below the ceiling, or "
        "interest was charged above the concessional rate, the approval stands "
        "and the breaches are still recorded. This is the case that shows the "
        "system is not just a refusal filter: it audits the decision's terms, not "
        "only its yes or no."))

    # ------------------------------------------------------------------- 7
    a(PageBreak())
    ex(H1("7", "L4 · The certificate"))
    a(P("A finding that cannot be carried to a grievance forum is not much use. "
        "The certificate is the portable form of the audit: a JSON record that "
        "names the decision, the clause, the citation, the date and the "
        "limitations, and that cannot be quietly altered.", "lead"))
    a(P("Design goals", "h2"))
    ex(BULLETS([
        "<b>Portable.</b> A single JSON object, printable, scannable as a QR code, "
        "readable on a phone.",
        "<b>Offline-verifiable.</b> Verification needs the record and a public key. "
        "No model, database, network or rule base.",
        "<b>Tamper-evident.</b> Every field is covered by a hash; every record is "
        "linked to the previous one.",
        "<b>Non-repudiable.</b> The issuer signs the hash with Ed25519; the key "
        "identifier is inside the signed payload.",
        "<b>Honest.</b> The record says how the ground was obtained, which day's "
        "law was applied, and whether the ground could be tested.",
    ]))
    a(P("What is signed", "h2"))
    a(P("The payload is an explicit list, not “everything on the result”. That "
        "matters: it keeps the record stable when internal fields change, and it "
        "forces a decision about what a reader needs. The fields group into five "
        "families."))
    ex(TBL([
        ["Family", "Fields", "Why"],
        ["Outcome", "final_decision, bank_decision, decision_source, gated, "
         "gate_rationale, unlawful_denial", "What happened and who decided."],
        ["Law", "controlling_clause, citation, citation_date, authority_weight, "
         "source_status, predicate, observed, threshold, margin, governing_clauses",
         "The provision a reader can look up."],
        ["Ground", "ground, ground_source, ground_inferred, ground_supported, "
         "ground_support_note, recorded_reason_code",
         "How much the legal conclusion can be trusted."],
        ["Date", "decision_date, law_as_at", "Which day's law was applied."],
        ["Entitlement", "kcc_eligible, kcc_scheme_loan, psl_entitled, "
         "collateral_free, subvention_eligible, small_or_marginal, "
         "landholding_hectares, effective_rate", "The intermediate findings."],
        ["Model", "model_top_driver, violations, model_version, rulebase_version, "
         "issuer_key_id", "Provenance and the full breach list."],
    ], [22, 96, 47]))
    a(P("Canonicalisation", "h2"))
    a(P("The hash must be identical whether the record is produced by Python or "
        "re-serialised by a browser. The certificate uses RFC 8785 JSON "
        "Canonicalisation Scheme (JCS), with one project-specific rule: integral "
        "floats are folded to integers. Without that rule, Python writes "
        "<b>0.0</b> for a landless applicant and JavaScript writes <b>0</b>; a "
        "browser that re-serialised an untouched certificate recomputed a "
        "different hash and was told the record had been altered. An accusation "
        "of tampering against an intact record is the worst failure this layer "
        "can have. A legacy encoding is still accepted, so ledgers written before "
        "the fix continue to verify."))
    a(P("The hash chain", "h2"))
    ex(CODE([
        "content   = canonical({seq, app_id, issued_at, payload, prev_hash})",
        "hash      = SHA-256(content)",
        "signature = Ed25519_sign(private_key, bytes.fromhex(hash))",
        "prev_hash = the hash of record seq-1 (GENESIS_HASH for seq 1)",
    ]))
    a(P("Altering any field of any past record changes its hash, which breaks "
        "its signature and every subsequent link. Deleting a record breaks the "
        "sequence. Inserting one requires re-signing the tail with the issuer's "
        "private key, which the verifier does not need to hold."))
    a(P("Keys and rotation", "h2"))
    a(P("The issuer key is generated locally on first use and stored in keys/ "
        "with mode 0600. The registry table records key_id, public key, validity "
        "window and revocation. A key identifier is inside the signed payload, so "
        "a certificate cannot be re-attributed to a different key. Rotation "
        "creates a new key; old certificates remain verifiable, and the verifier "
        "reports a superseded key rather than pretending the record is current. A "
        "revoked key still verifies cryptographically, but the reader is told when "
        "and why it was revoked — which is what decides how much the record is "
        "worth."))
    a(P("What a record looks like", "h2"))
    ex(CODE([
        "{",
        "  \"seq\": 1,",
        "  \"app_id\": \"A-1\",",
        "  \"issued_at\": \"2026-10-20T...\",",
        "  \"payload\": {",
        "     \"final_decision\": \"mandatory_review\",",
        "     \"controlling_clause\": \"KCC-MC/4\",",
        "     \"citation\": \"Master Circular - Kisan Credit Card (KCC) Scheme, ...\",",
        "     \"citation_date\": \"2018-07-04\",",
        "     \"law_as_at\": \"2026-09-01\",",
        "     \"ground\": \"landholding\",",
        "     \"ground_source\": \"recorded_reason_code\",",
        "     \"ground_inferred\": false,",
        "     \"ground_supported\": null,",
        "     \"ground_support_note\": \"the ground 'landholding' is not one ...\",",
        "     \"gated\": true,",
        "     \"violations\": [ ... ]",
        "  },",
        "  \"prev_hash\": \"000...000\",",
        "  \"hash\": \"...\",",
        "  \"signature\": \"...\",",
        "  \"issuer_pubkey\": \"...\",",
        "  \"issuer_key_id\": \"...\"",
        "}",
    ]))
    a(P("The record contains the issuer's public key for convenience, but a "
        "verifier must never treat the key carried on the certificate as proof. "
        "Whoever forges a record can put their own key on it. Verification uses "
        "the registry's key for the stated key_id, or a key the caller obtained "
        "out of band."))

    # ------------------------------------------------------------------- 8
    a(PageBreak())
    ex(H1("8", "L5 · Verification"))
    a(P("Verification is deliberately separate code. It imports the canonical "
        "form and the public-key helpers, and nothing from the model, the rule "
        "base or the API.", "lead"))
    ex(TBL([
        ["Level", "Function", "What the verifier must hold", "What it proves"],
        ["1", "verify_certificate(cert, pubkey_hex)", "Certificate + 32-byte public key",
         "The fields are unchanged and the signature is valid."],
        ["2", "verify_certificate_against_registry(cert, db_path, pinned=None)",
         "Certificate + ledger's key registry, or a pinned key",
         "Level 1, plus which key signed it and that key's status."],
        ["3", "verify_chain(db_path)", "The ledger database",
         "Every record links to the real previous hash; no gap, no alteration."],
    ], [9, 52, 54, 50], mono_cols=(1,)))
    a(P("What the checks return", "h2"))
    a(P("Level 1 returns ok plus a list of reasons. Level 2 returns integrity, "
        "key_id and key_status — active, superseded, revoked, pinned, pre-registry "
        "or unknown — and produces a warning, not a failure, for a revoked key. "
        "Level 3 walks the chain and reports the first broken link, with the "
        "sequence number. The distinction between a cryptographic failure and a "
        "trust warning is deliberate: a revoked key does not make an old record "
        "unreadable, but it does change how much the record should be relied on."))
    a(P("Adversarial testing", "h2"))
    a(P("Part C of the evaluation mutates certificate fields — decision, clause, "
        "amounts, date, ground — and expects detection. The measured result is "
        f"<b>{F['tamper']}</b> detected. The tests also cover: a signature from a "
        "different key, a hash recomputed by an attacker, a record deleted from "
        "the middle, a forged key carried on the certificate, a registry key that "
        "does not exist, and a legacy-encoded record."))
    a(P("What verification does not prove", "h2"))
    ex(CALLOUT(
        "It proves the record is the record the issuer signed. It does not prove "
        "the issuer was right. A certificate can be perfectly intact and still "
        "rest on a wrong reading of the law, a false fact supplied by the lender, "
        "or an inferred ground. That is why the payload carries the ground "
        "source, the inference flag and law_as_at: a verifier is told what to "
        "discount.", WARN, "#fbf7ef"))

    # ------------------------------------------------------------------- 9
    a(PageBreak())
    ex(H1("9", "L6 · API and interfaces"))
    a(P("There are two readers. A caseworker needs clause identifiers, breaches "
        "and a verify button. A farmer needs plain language, his own language, "
        "and somewhere to take it. The interface is built twice for that reason.", "lead"))
    a(P("Endpoints", "h2"))
    ex(TBL([
        ["Method", "Path", "Purpose"],
        ["GET", "/", "Caseworker console"],
        ["GET", "/certificate/{seq}", "Farmer-facing certificate page"],
        ["GET", "/api/health", "Liveness"],
        ["POST", "/api/audit", "Run an audit, issue a certificate"],
        ["POST", "/api/verify", "Verify a certificate (optional pinned key)"],
        ["GET", "/api/ledger/verify", "Walk the whole chain"],
        ["GET", "/api/keys", "Key registry and status"],
        ["GET", "/api/instruments?on_date=", "Instruments in force on a date"],
        ["GET", "/api/reason-codes", "Accepted reason-code vocabulary"],
        ["GET", "/api/calibration", "Corpus calibration figures"],
        ["GET", "/api/audit-log", "Who called what, append-only"],
        ["GET", "/api/qr/{seq}", "QR code for offline verification"],
    ], [15, 64, 86], mono_cols=(1,)))
    a(P("Startup and state", "h2"))
    a(P("The application loads the model, the Prolog engine, the classifier and "
        "the certificate authority once at startup, not per request. That is why "
        "an audit completes in about 5 ms once warm, and why the first request "
        "after a restart can take a few seconds while SWI-Prolog loads. The heavy "
        "objects are process-wide and the engine is serialised where it must be."))
    a(P("Security posture", "h2"))
    ex(BULLETS([
        "API keys are supplied through the environment as name:key pairs. Without "
        "KISANCERT_API_KEYS, authentication is off and the server logs that fact "
        "rather than pretending otherwise.",
        "Each caller is rate-limited, and every call is written to an append-only "
        "audit log with the caller, path and outcome.",
        "Request models bound every field: text length, rupee amounts, acres, "
        "credit score, and enum-like decision values. Invalid dates and facts "
        "return 400 with a specific message.",
        "The farmer certificate page requires the same key as the API; it is not "
        "an unauthenticated public page in the default configuration.",
        "There is no TLS in the demo, no user management and no DPDP assessment. "
        "Those are deployment work, and section 15 says so.",
    ]))
    a(P("The caseworker console", "h2"))
    a(P("Six presets cover the interesting cases: tenant farmer with collateral, "
        "thin file in Karnataka, genuine prior default, the same facts judged in "
        "2024, a refusal in the bank's own words, and the tenant farmer before "
        "the registry's KCC rules. The result panel shows the outcome banner, the "
        "controlling clause, the breach list with citations, the ground source, "
        "the trace, and Verify and Tamper-test buttons. A registry tab shows what "
        "was in force on a chosen date."))
    a(P("The farmer page", "h2"))
    a(P("The farmer page is generated in English, Hindi, Kannada, Marathi and "
        "Tamil. Two rules govern it. The citation is never translated: a "
        "translated circular number is useless to the officer who has to look it "
        "up. And non-English pages carry a visible caution that the translation "
        "has not been checked by a native speaker and that English is "
        "authoritative. The page shows the outcome, the bank's reason in words, "
        "what the rule says, where to take it, and a QR code for verification."))
    a(P("A note on the translations", "h2"))
    a(P("They were produced without a native speaker's review. The interface says "
        "so, tests assert the shape of every entry, and the deployment note is "
        "explicit: have each string checked by someone who speaks the language and "
        "understands the scheme before using this with real applicants."))

    # ------------------------------------------------------------------ 10
    a(PageBreak())
    ex(H1("10", "Datasets and resources"))
    a(P("Several sources of evidence sit behind the system: two official statistical "
        "surveys, one external machine-learning benchmark, twelve external legal "
        "instruments, a small corpus of real refusal language, and a synthetic "
        "corpus generated from the surveys. They are not interchangeable, and "
        "the guide keeps them separate.", "lead"))
    ex(TBL([
        ["Resource", "What it is", "Size", "Used for"],
        ["NSS Report 587", "Situation Assessment of Agricultural Households, "
         "77th round, 2019 (NSO, MoSPI, 2021)", f"{F['nss_households']} households",
         "Population marginals: land, income, debt, loan source, tenancy"],
        ["Agriculture Census 2015-16", "All India Report on Operational Holdings, "
         "Phase-I", f"{F['agcensus']} holdings",
         "Independent check on the small/marginal share"],
        ["UCI German Credit", "Statlog German Credit Data (Hofmann), DOI 10.24432/C5NC77",
         "1,000 rows", "External check on the risk model: real repayment labels"],
        ["RBI and state instruments", "KCC, PSL, collateral, subvention, two state advisories",
         f"{F['external_instruments']} external entries", "The rule base and its dates"],
        ["Refusal phrasings", "Institutional and press language, machine-checked "
         "verbatim", "270 rows (35 fetched)", "Reason classifier training and evaluation"],
        ["Synthetic corpus", "Generated applications calibrated to the surveys",
         f"{F['corpus']} applications", "Consistency evaluation and demonstrations"],
    ], [30, 66, 32, 37]))
    a(P("What is real and what is modelled", "h2"))
    a(P("Every applicant in the synthetic corpus is generated, but the population "
        "they are drawn from is real. State, landholding, farmer category, loan "
        "amount, income and activity are drawn from named NSS statements; the "
        "small/marginal share is checked against the Census. Three fields are "
        "modelled rather than observed: a latent credit score, a repayment "
        "outcome, and the lender's decision. There is no public dataset of Indian "
        "bank refusal decisions, so the decision layer has to be modelled."))
    a(P("The model's one free parameter is fitted to a real measured quantity. "
        "Part E of the evaluation reports how close the corpus lands to the "
        "published marginals: the largest size-class deviation is "
        f"<b>{F['dev_size']} points</b> and the largest access deviation is "
        f"<b>{F['dev_access']} points</b>, across classes with at least 50 rows. "
        "The thin classes are reported separately rather than hidden."))
    a(P("Calibration against the published marginals", "h2"))
    ex(TBL([
        ["Size class", "Share published", "Share corpus", "Bank access published",
         "Bank access corpus", "Mean loan published", "Mean loan corpus"],
        ["<0.01 ha", "0.6%", "0.7%", "28.0%", "29.4%", "26,883", "23,624"],
        ["0.01-0.40", "34.2%", "33.8%", "62.5%", "62.4%", "33,220", "32,834"],
        ["0.40-1.00", "35.6%", "35.1%", "64.0%", "63.9%", "51,933", "50,353"],
        ["1.01-2.00", "17.7%", "18.3%", "70.8%", "70.7%", "94,498", "95,321"],
        ["2.01-4.00", "8.6%", "8.7%", "73.0%", "72.3%", "175,009", "174,893"],
        ["4.01-10.00", "2.8%", "2.9%", "80.5%", "79.6%", "326,766", "324,846"],
        ["10.00+", "0.4%", "0.5%", "68.4%", "72.7%", "791,132", "861,301"],
        ["All", "100%", "100%", "69.6%", "-", "74,121", "74,479"],
    ], [22, 23, 20, 25, 22, 27, 24]))
    a(P("The smallest and largest classes have fewer than 50 rows, so their "
        "proportions are noisy; they are marked in the evaluation output rather "
        "than used to claim a tight fit. The small and marginal share is 87.95% "
        "in the corpus against 86.07% in the Census — an independent check, "
        "because the Census was not used to generate the corpus.", "small"))
    a(P("How the data is built", "h2"))
    ex(CODE([
        "python3 -m src.data.fetch_real     # download the two published PDFs",
        "python3 -m src.data.extract_real   # parse tables -> data/real/*.csv",
        "python3 -m src.data.augment -n 5000 # generate the calibrated corpus",
        "python3 -m src.model.train          # risk model + SHAP + benchmark",
        "python3 -m src.model.train_reason_classifier  # classifier + floor",
    ]))
    a(P("The extraction is not a transcription. It parses the published PDFs with "
        "pdftotext and asserts the totals: all-India mean loan Rs 74,121, "
        "institutional share 69.6%, 93.09 million agricultural households, "
        "146,454 thousand holdings, 157,817 thousand hectares, and a small and "
        "marginal share of 86.08%. If a number moves, extraction fails rather "
        "than emitting a plausible table. Every CSV carries the statement number "
        "it came from."))
    a(P("Licensing and availability", "h2"))
    ex(BULLETS([
        "NSS and Agriculture Census reports are public Government of India "
        "publications; the parsed tables and their provenance are committed.",
        "The UCI German Credit data is CC BY 4.0; it is not committed to the "
        "repository, and ./demo.sh setup notes where to obtain it.",
        "The refusal phrasings are short quotations used for research, with "
        "sources recorded per row and a tier table explaining what each tier is "
        "worth.",
        "Signing keys are generated locally and are not committed. A fresh clone "
        "creates its own issuer key and ledger.",
    ]))

    # ------------------------------------------------------------------ 11
    a(PageBreak())
    ex(H1("11", "One application, end to end"))
    a(P("This is the flagship demo, with the actual values observed on a run. "
        "Every field quoted below comes from the live pipeline, not from a "
        "mock-up.", "lead"))
    a(P("The facts", "h2"))
    ex(TBL([
        ["Field", "Value", "Field", "Value"],
        ["State", "Bihar", "Farmer category", "tenant_farmer"],
        ["Landholding", "0.0 acres", "KCC registered", "yes"],
        ["Activity / crop", "crop_production / paddy", "Loan amount", "Rs 1,20,000"],
        ["Annual income", "Rs 1,80,000", "Existing EMI", "Rs 1,500"],
        ["Credit score", "700", "Prior default", "no"],
        ["Collateral demanded", "yes", "Rate charged", "9.5%"],
        ["Repaid on time", "yes", "Lender decision", "deny"],
        ["Recorded reason", "no_land_title", "Decision date", "2026-09-01"],
    ], [38, 45, 38, 44]))
    a(P("Step 1 — resolve the ground", "h2"))
    a(P("The recorded code no_land_title is in REASON_CODE_MAP and maps to the "
        "fact <b>landholding</b>. The source is <b>recorded_reason_code</b> and "
        "the ground is not inferred. This is the strongest evidential position: "
        "the legal conclusion rests on the bank's own statement of why it "
        "refused."))
    a(P("Step 2 — derive the law", "h2"))
    ex(TBL([
        ["Predicate", "Result", "Why"],
        ["kcc_eligible", "true", "Para 4(ii) covers tenant farmers"],
        ["kcc_scheme_loan", "true", "Crop loan under the scheme"],
        ["psl_entitled", "true", "PSL 9.1(A)(v) treats KCC loans as farm credit"],
        ["small_or_marginal", "true", "Landless tenant within the 2 ha ceiling"],
        ["collateral_free", "true", "Rs 1,20,000 is below the Rs 2,00,000 ceiling"],
        ["subvention_eligible", "true", "Short-term crop loan through KCC"],
        ["effective_rate", "4%", "7% concessional rate less 3% prompt-repayment incentive"],
    ], [40, 22, 103]))
    a(P("Step 3 — find every breach", "h2"))
    ex(TBL([
        ["Clause", "Finding", "Authority"],
        ["COLL-24/collateral-demand",
         "Collateral demanded on a loan at or below the collateral-free ceiling",
         "RBI/2024-2025/96, binding"],
        ["KCC-MC/4",
         "Entitled farmer without land title denied on landholding",
         "RBI/2018-19/10, binding"],
        ["MISS-2526/rate-overcharge",
         "Interest charged above the concessional rate for a subvention-eligible loan",
         "RBI/2025-26/193, binding"],
    ], [50, 70, 45], mono_cols=(0,)))
    a(P("Step 4 — gate the refusal", "h2"))
    a(P("The lender denied; the denial is unlawful; the final decision becomes "
        "<b>mandatory_review</b> and <b>gated = true</b>. The rationale is: "
        "“Refusal blocked: the ground given is impermissible under KCC-MC/4. "
        "Escalated to mandatory human review.” The redressal channel names the "
        "RBI Ombudsman under the 2026 scheme and the District Level Consultative "
        "Committee."))
    a(P("Step 5 — issue the certificate", "h2"))
    a(P("The certificate records controlling clause <b>KCC-MC/4</b>, citation "
        "date 2018-07-04, <b>law_as_at 2026-09-01</b>, authority binding, source "
        "verified, and three violations. It also records "
        "<b>ground_supported = null</b> with the note that landholding is not a "
        "ground the application data can test. That null is not a bug: it stops "
        "the certificate claiming a factual check it did not perform."))
    a(P("Step 6 — verify", "h2"))
    a(P("The verifier recomputes the canonical hash, checks the Ed25519 signature "
        "with the registry key for the stated key_id, and reports integrity OK, "
        "key status active. If one field is changed — say final_decision from "
        "mandatory_review to approve — the hash changes, the signature fails, and "
        "the chain check names the first broken sequence."))
    a(P("The other path: free text", "h2"))
    a(P("If the bank writes “Applicant could not furnish land ownership "
        "documents”, the exact map fails, the classifier reads <b>landholding</b> "
        "at 0.9943, above the 0.99 floor, and the source becomes "
        "<b>classified_from_text</b> with <b>ground_inferred = true</b>. The same "
        "clause fires; the certificate tells the reader the ground was read from "
        "words, not recorded as a category."))
    a(P("And the abstention", "h2"))
    a(P("If the bank writes “patta not available”, the classifier ranks "
        "landholding first at 0.9866 but below the 0.99 floor. It abstains. No "
        "rule is tested, the refusal stands, and the system does not silently "
        "guess on a case it cannot read confidently. This is the most important "
        "negative result in the project."))

    # ------------------------------------------------------------------ 12
    a(PageBreak())
    ex(H1("12", "Evaluation"))
    a(P("The evaluation is six tracks because one number cannot answer six "
        "different questions. Each track names what it can and cannot establish.", "lead"))
    ex(TBL([
        ["Track", "Question", "n", "Result"],
        ["A · Golden cases", "Does the engine agree with 22 cases hand-written "
         "from the instruments, independent of the generator?", "22", "22/22"],
        ["B1 · Deployment path", "With the lender's decision and reason code, "
         "does the pipeline reproduce the generator's legal labels?", "1,000",
         "every measure 100%"],
        ["B2 · Fallback path", "With no decision and no reason, how much accuracy "
         "does the fallback cost?", "1,000",
         "ground 74.0%, binding 94.5%"],
        ["C · Tamper detection", "Are mutated certificate fields always detected?",
         "100", f"{F['tamper']}"],
        ["D · Temporal boundaries", "Does the right instrument govern at every "
         "boundary?", f"{F['boundaries']}", f"{F['boundaries']} · {F['outcomes']}"],
        ["E · Calibration", "Does the corpus match the published marginals?", "5,000",
         f"max dev {F['dev_access']} pts"],
        ["F · Reproducibility", "Does the same assessment reproduce after the law "
         "moves on?", "5", f"{F['repro']}"],
    ], [30, 89, 20, 26]))
    a(P("What the 100% in B1 means", "h2"))
    a(P("It is a consistency check, not external validation. The generator "
        "produces a lawful outcome from its own reading; the engine produces a "
        "lawful outcome from the Prolog encoding. If both implement the same "
        "reading, they agree. The number is evidence that the pipeline does not "
        "drop facts, mis-map codes or lose clauses. It is not evidence that the "
        "reading is right — the golden cases and the provenance review are for "
        "that. The 100% did catch a real defect, which is why it is kept."))
    a(P("What the fallback costs", "h2"))
    a(P("B2 removes the lender's decision and reason code, forcing the model to "
        "supply both. Binding accuracy falls from 100% to <b>94.5%</b>. Inferred "
        "ground matches the recorded one <b>74.0%</b> of the time (248/335). The "
        "evaluation prints an explicit warning that this flatters the fallback: "
        "in the corpus the recorded reason is a function of the same features the "
        "model sees, so the model can learn it. In a real deployment the "
        "adverse-action code comes from the lender's policy and would agree less "
        "often. Even so, the ground is wrong in one refusal in four."))
    a(P("The other tracks", "h2"))
    ex(BULLETS([
        "<b>Part A</b> is the only place the engine can fail against an "
        "independent reading. The 22 cases were written from the circular text, "
        "not generated from the rule base.",
        "<b>Part C</b> mutates fields and checks detection: 100 of 100.",
        "<b>Part D</b> checks the governing clause at every instrument boundary "
        "(53 of 53) and 13 pairs where the same facts must produce a different "
        "outcome by date.",
        "<b>Part E</b> compares the corpus with NSS and Census marginals, "
        "reporting thin classes separately.",
        "<b>Part F</b> replays assessments after the registry changes to confirm "
        "that prior decisions remain reproducible.",
    ]))
    a(P("The test suite", "h2"))
    a(P("717 collected cases from 268 test functions in 14 modules. They are not "
        "all unit tests; several are adversarial."))
    ex(TBL([
        ["Module", "Cases", "What it protects"],
        ["test_kisancert.py", "132", "End-to-end behaviour, certificate shape, translations"],
        ["test_reason_classifier.py", "51", "Floor, abstention, unsafe decisions, vocabulary"],
        ["test_verifier_trust.py", "16", "Forged keys, pinned keys, key status, chain"],
        ["test_bad_input.py", "14", "Typed rejection of malformed facts and dates"],
        ["test_legacy_encoding.py", "13", "Old ledgers still verify"],
        ["test_factual_strings.py", "8", "Citations and clause strings cannot drift"],
        ["test_properties.py", "7", "Invariants across generated inputs"],
        ["test_ground_vocabulary.py", "7", "Every ground maps to a testable fact"],
        ["test_boundaries.py", "5", "Ceilings, thresholds, date edges"],
        ["test_claims_wording.py", "4", "The UI cannot overclaim"],
        ["test_prolog_exhaustive.py", "4", "Rule families resolve at every date"],
        ["test_engine_concurrency.py", "4", "Facts do not leak between audits"],
        ["test_farmer_page_needs_a_key.py", "2", "The farmer page is not public"],
        ["test_ledger_concurrency.py", "1", "The chain does not fork under writers"],
    ], [50, 14, 101], mono_cols=(0,)))
    a(P("The suite takes about 107 seconds, most of it in the Prolog and "
        "end-to-end tests. The check script runs the suite, all six tracks and "
        "the eight real cases before a review."))

    # ------------------------------------------------------------------ 13
    a(PageBreak())
    ex(H1("13", "The eight real cases"))
    a(P("The synthetic corpus is calibrated but generated. This file is "
        "different: each case is a fact pattern reconstructed from a documented "
        "incident, with the source named and the assumed parameters marked.", "lead"))
    ex(TBL([
        ["#", "Incident", "Lender", "Outcome", "Verdict"],
        ["R1", "Karnataka: refusal on a bureau score after the State told banks "
         "not to", "deny, low_credit_score", "review", "addressed"],
        ["R2", "Maharashtra: CIBIL score used for a crop loan after the 2024 direction",
         "deny, low_credit_score", "review", "addressed"],
        ["R3", "Tamil Nadu: cooperative demanded a CIBIL score; no standing direction",
         "deny, low_credit_score", "deny", "<b>known gap</b>"],
        ["R4", "Tenant farmer refused for want of land records", "deny, no_land_title",
         "review", "addressed"],
        ["R5", "Share cropper refused; landowner would not sign", "deny, no_land_ownership_proof",
         "review", "addressed"],
        ["R6", "Collateral taken on a Rs 1,20,000 loan, after the ceiling rose",
         "approve", "approve + breach", "addressed"],
        ["R7", "The same collateral demand in June 2024, when the ceiling was lower",
         "approve", "approve, no breach", "correct negative"],
        ["R8", "Cooperative demanded an NOC from a nationalised bank", "deny, noc_not_produced",
         "deny", "<b>known gap</b>"],
    ], [8, 62, 44, 30, 21]))
    a(P("“review” is shorthand for mandatory_review, the blocked-and-escalated "
        "outcome. “correct negative” means the system correctly found no breach "
        "on a date when the law permitted the demand.", "small"))
    a(P("The two gaps, stated plainly", "h2"))
    a(P("<b>R3</b> fails because Tamil Nadu has no standing direction of the "
        "Karnataka or Maharashtra kind. The system does not invent one. Adding it "
        "is a registry entry if and when such an instrument exists."))
    a(P("<b>R8</b> fails for a deeper reason: an NOC requirement is not a "
        "<i>reason</i> for refusal in the sense the system audits. It is a "
        "procedural barrier imposed by a State cooperative department. A "
        "reason-based auditor cannot see a barrier that is not recorded as a "
        "ground. That is a limit of the approach, not a missing rule."))
    a(P("A third gap found by reading the code", "h2"))
    a(P("kcc_registered is accepted as a ground but no rule tests it. A "
        "priority-sector-entitled farmer refused purely for not holding a KCC is "
        "therefore left refused. No circular available to the project settles "
        "whether that is lawful, so no rule was written. The gap is recorded and "
        "pinned by a test rather than papered over."))
    a(P("The attack that defeats the whole approach", "h2"))
    ex(CALLOUT(
        "A bank that wants to refuse unlawfully can write a different reason "
        "code. The system checks what the bank <b>says</b>, not what it "
        "<b>did</b>. No reason-based auditor can close that gap without access to "
        "the lender's internal decision record. It is stated here because a "
        "reviewer will find it, and because a system that hides it is less "
        "trustworthy than one that names it.", BAD, "#fbf4f3"))
    a(P("Why 6 of 8 is the right headline", "h2"))
    a(P("The point of the exercise was to find out which reported harms the "
        "system addresses, not to score well. Six addressed, two documented gaps, "
        "zero unexpected misses is a more useful result than eight of eight would "
        "be, because it locates the boundary of the method."))

    # ------------------------------------------------------------------ 14
    a(PageBreak())
    ex(H1("14", "Defects and lessons"))
    a(P("Nineteen defects were found and fixed during development. Each has a "
        "regression test. A pattern runs through several of them: a silent "
        "fallback where the system should have refused.", "lead"))
    a(P("Five that matter", "h2"))
    ex(TBL([
        ["Defect", "What happened", "Fix", "Why it matters"],
        ["16 · Date text comparison",
         "Dates were compared as text. 01/09/2026 sorted before every rule, so no "
         "law was in force and a tenant farmer was left refused.",
         "Reject any non-ISO date with InvalidDecisionDate; 26 tests.",
         "A silent wrong answer on the flagship case."],
        ["Gate direction", "An earlier gate set the outcome to the lawful outcome "
         "unconditionally, converting some approvals into refusals.",
         "Enforce only where the lender denied and the denial is unlawful.",
         "A compliance tool must never worsen an outcome."],
        ["Decimal encoding", "Python wrote 0.0 for a landless applicant, "
         "JavaScript wrote 0. An untouched certificate could be reported as altered.",
         "Fold integral floats; accept the legacy encoding.",
         "A false tamper accusation destroys trust in the ledger."],
        ["18 · 9.4(iii) qualifier", "Every landless category counted as small and "
         "marginal whatever area was worked; a share cropper on 20 ha was SMF.",
         "Apply the 2 ha ceiling to landless categories.",
         "A rule that over-protects is still a wrong rule."],
        ["Clause detail fallback", "An unrecognised clause fell through to a "
         "credit-score predicate on the certificate.",
         "Return “no predicate-level detail recorded”.",
         "A certificate must never state a test that was not applied."],
    ], [26, 61, 44, 34]))
    a(P("The pattern", "h2"))
    a(P("The silent-fallback defects share a shape: an input the code did not "
        "understand was treated as a benign default. A bad date became “no law "
        "in force”. An unknown clause became a credit test. A float type "
        "difference became tampering. The gate defect is the same mistake in a "
        "different place: it treated “lawful” as “required”. In every case the "
        "system produced a confident, wrong answer instead of an error."))
    ex(CALLOUT(
        "The design rule that came out of this: <b>when the system cannot "
        "establish the premise of an audit, it must say so and stop, not fall "
        "back to a plausible answer.</b> That rule now governs date parsing, "
        "clause detail, ground resolution and certificate encoding.", GOOD, "#f4f8f5"))
    a(P("Why show defects at all", "h2"))
    a(P("Every project shows what worked. The defect walkthrough is the strongest "
        "evidence that the system was attacked by its author. It is also the most "
        "useful part for a reviewer: it shows where the failure modes are, and it "
        "demonstrates that the tests were written to catch them rather than to "
        "confirm the happy path."))

    # ------------------------------------------------------------------ 15
    a(PageBreak())
    ex(H1("15", "Honest limits"))
    a(P("A review is mostly a search for the boundary. This section states it "
        "before the reviewer finds it.", "lead"))
    ex(TBL([
        ["Limit", "What it means", "What would fix it"],
        ["Reason-based blindness", "A barrier not recorded as a reason (an NOC "
         "demand) is invisible.", "Audit the documentary process, not only the reason."],
        ["A lender can lie", "A different reason code defeats the check.",
         "Access to the lender's internal decision record and audit trail."],
        ["Registry coverage", "The scheme starts in 1998; only verified instruments "
         "are encoded. Pre-2016 circulars are absent.", "Extend the registry "
         "backwards with verified instruments."],
        ["Synthetic decision layer", "No public data of Indian bank refusals; the "
         "decision layer is modelled.", "A data-access agreement with a bank or "
         "a regulator."],
        ["Classifier near-silence", "Acts on about 1 in 17 real phrasings at a safe floor.",
         "More real training text, ideally from bank letters."],
        ["Translations", "Five languages, no native-speaker review. English authoritative.",
         "Have each string checked by a speaker who knows the scheme."],
        ["Deployment", "Auth optional, no TLS, single SQLite writer, no DPDP assessment.",
         "Harden for production before real applicant data."],
        ["Maturity", "TRL 4: laboratory validation, not field validation.",
         "Pilot with real records and human caseworkers."],
    ], [32, 73, 60]))
    a(P("The attack, in one paragraph", "h2"))
    a(P("KisanCert audits the reason the bank records. A bank determined to refuse "
        "unlawfully can record a lawful-sounding reason, and the audit will find "
        "nothing. This is not a bug that can be fixed inside the reason-based "
        "design; it is the design's boundary. The mitigation is institutional: "
        "access to the lender's decision record, or an audit that compares the "
        "stated reason with the applicant's file and the officer's notes. The "
        "project implements the second, narrower check where the application data "
        "can contradict the ground, and marks the rest as untestable."))
    a(P("What would change the verdict", "h2"))
    ex(BULLETS([
        "A set of real refusal records with the bank's own reason codes, so the "
        "fallback path can be measured against something it did not generate.",
        "A field pilot comparing the certificate with what a grievance officer "
        "can actually act on.",
        "A native-speaker review of the five language packs.",
        "A legal review of the encoded readings by someone qualified in Indian "
        "banking regulation — the provenance document is evidence of care, not a "
        "substitute for qualified advice.",
    ]))
    a(P("What the project does not claim", "h2"))
    a(P("It does not claim that its reading of the law is authoritative. It does "
        "not claim that 100% consistency is validation. It does not claim that the "
        "risk model is a good credit model for India. It does not claim that the "
        "classifier is useful yet. It does not claim that the Ombudsman will grant "
        "relief. It does not claim production readiness. The strength of the work "
        "is that each of those claims is explicitly declined."))

    # ------------------------------------------------------------------ 16
    a(PageBreak())
    ex(H1("16", "The demonstration"))
    a(P("Fourteen minutes, eight beats. The order is deliberate: evidence first, "
        "system second, defect third, honesty last.", "lead"))
    a(P("Before you walk in", "h2"))
    ex(CODE([
        "./demo.sh check        # expect 717 passed, 14 measures at 100%,",
        "                       # 6 of 8 real cases addressed",
        "./demo.sh serve        # leave it running; startup takes ~15 seconds",
    ]))
    a(P("Open two tabs: <b>http://127.0.0.1:8077/</b> for the console and "
        "<b>http://127.0.0.1:8077/certificate/1</b> for the farmer page. Tab 2 "
        "will say “No certificate numbered 1” until beat 2 creates it. That is "
        "correct; reload it at beat 5. Have one terminal in the project folder."))
    ex(TBL([
        ["Beat", "What you do", "What it shows", "Min"],
        ["1", "./demo.sh data", "The 52-point credit gap; the rule already exists", "2"],
        ["2", "Preset “Tenant farmer + collateral”, Audit", "Refusal blocked; two "
         "extra breaches found", "2"],
        ["3", "Preset “Refusal in the bank's own words”; then type “patta not available”",
         "The classifier closes a gap, and abstains honestly", "2"],
        ["4", "Preset “Before the registry's KCC rules (2018)”; compare 2026-09-01",
         "Same facts, different law, different outcome", "2"],
        ["5", "Tab 2, reload, switch to Tamil", "The farmer's own readable certificate", "2"],
        ["6", "Verify, then Tamper test", "One changed field breaks the chain", "1"],
        ["7", "./demo.sh defect", "A date format that silently defeated the system", "2"],
        ["8", "./demo.sh real", "Six addressed, two documented gaps", "1"],
    ], [10, 72, 68, 10]))
    a(P("The lines that matter", "h2"))
    a(P("Beat 1: “The rules already protect these farmers. The gap is not the "
        "rule. It is that nobody checks whether a refusal obeyed it.”", "quote"))
    a(P("Beat 2: “The refusal has been stopped before it was issued and sent for "
        "human review, because paragraph 4 covers tenant farmers explicitly, so "
        "the absence of land title is not a lawful ground.”", "quote"))
    a(P("Beat 3: “It ranks the right ground 31 times out of 35, and acts on only "
        "one case in seventeen. It is safe and nearly silent. I did not lower the "
        "floor to make the number look better.”", "quote"))
    a(P("Beat 7: “It produced no error. It just quietly gave the wrong answer, on "
        "the exact case the system was built for.”", "quote"))
    a(P("Beat 8: “Six are addressed. Two are not, and I have documented both. "
        "There is also an attack that defeats the whole thing: a bank can simply "
        "write a different reason code.”", "quote"))
    a(P("If you have five minutes", "h2"))
    a(P("Beats 1, 2 and 7. The problem, the system working, and the defect you "
        "found. If the audience is technical and asks about machine learning, do "
        "beat 3 and nothing else."))
    a(P("Recovery", "h2"))
    ex(BULLETS([
        "Port in use: pkill -f uvicorn, then ./demo.sh serve.",
        "Certificate 1 missing: beat 2 has not run yet; reload after it.",
        "Slow first request: SWI-Prolog and the model load at startup.",
        "A preset shows an unexpected number: run ./demo.sh check before blaming "
        "the demo; the committed evaluation is the reference.",
    ]))
    a(P("What not to say", "h2"))
    ex(BULLETS([
        "Do not call 100% “accuracy” or “validation”. It is consistency between "
        "two implementations of one reading.",
        "Do not say the corpus is real bank data. The population is real; the "
        "decisions are modelled.",
        "Do not say the Ombudsman will overturn the refusal. The channel is "
        "named, not promised.",
        "Do not say the classifier is production-ready. It is safe and nearly "
        "silent.",
        "Do not say the system prevents all unlawful refusals. It audits stated "
        "reasons, and a lender can state a different one.",
    ]))

    # ------------------------------------------------------------------ 17
    a(PageBreak())
    ex(H1("17", "Question bank"))
    a(P("Fifteen questions a reviewer is likely to ask, with answers that match "
        "the evidence.", "lead"))
    qa = [
        ("Why is the accuracy exactly 100%?",
         "Compliance is not a prediction. Given correct facts and a correct "
         "reading, the provision decides the matter. The 100% is two "
         "implementations of the same reading agreeing — a consistency check, not "
         "validation. It did catch a real defect. The 22 golden cases, written "
         "from the circular text, are where the engine can actually fail."),
        ("Is the dataset real or synthetic?",
         "The population is real: 58,035 households, every characteristic traced "
         "to a named table in a named government report. The bank decision layer "
         "is modelled, because no such data is public. Its one free parameter is "
         "fitted to a real measured quantity, and the evaluation reports how "
         "close it lands: within 0.94 percentage points on bank access and 0.57 "
         "on size share."),
        ("Where is the “neuro” in neuro-symbolic?",
         "Two places, doing different jobs. The risk model is the thing being "
         "audited, not the contribution; on real German repayment data it scores "
         "about 0.78 AUC over a hundred splits. The text classifier feeds the "
         "symbolic layer rather than replacing it. The symbolic side is always "
         "authoritative."),
        ("Is the machine learning any good?",
         "On real text it ranks the correct ground 31 times out of 35. At the "
         "confidence floor that keeps it safe, it acts on only one case in "
         "seventeen. It is safe and nearly silent. The committed evaluation says "
         "exactly that."),
        ("Why Prolog instead of Python rules?",
         "Because the output has to be a derivation with a clause and a date, not "
         "a boolean. Prolog's facts, rules and query model map directly onto "
         "“which instrument was in force, which paragraph fired, and what "
         "follows”. It also lets the registry be data rather than code."),
        ("Is this legal advice?",
         "No. It is a compliance auditor that names a provision and a forum. It "
         "escalates to human review and does not overturn decisions. The encoded "
         "readings were checked against published text, but the project does not "
         "claim qualified legal review."),
        ("Can a bank just lie about the reason?",
         "Yes. That is the stated attack. The system checks what the bank says, "
         "not what it did. Closing it needs access to the lender's internal "
         "decision record, which is a data-access and institutional problem, not "
         "a programming one."),
        ("Does it ever make an approval worse?",
         "No. The gate is one-directional. An earlier version did, and that was "
         "fixed and tested. Approvals stand; breaches beside an approval are "
         "recorded but do not change the decision."),
        ("Why a certificate and a hash chain?",
         "Because the finding has to travel. A farmer needs a document an officer "
         "can verify without the bank's systems. Hashing makes alteration "
         "detectable; Ed25519 makes forgery detectable; the chain makes deletion "
         "or insertion detectable. None of that requires a blockchain."),
        ("Does it scale?",
         "The pipeline is about 5 ms per audit warm and 6 ms at p95 on the "
         "evaluation machine, and verifying a 200-certificate chain takes about "
         "77 ms. The demo is a "
         "single process with SQLite, which is appropriate for a laboratory. "
         "Scaling needs a real database, a key service and concurrency control, "
         "not a rewrite of the logic."),
        ("What is novel here?",
         "Not the idea of rules-as-code, and not adverse-action explanation. The "
         "defensible contribution is point-in-time legal evaluation wired into a "
         "certificate: the same facts produce a different, explained outcome "
         "because the registry's content differs by date, and the record proves "
         "which day's law was applied."),
        ("What would you do next?",
         "Get real refusal records, extend the registry backwards with verified "
         "instruments, have the translations reviewed, and run a field pilot with "
         "caseworkers. The next step is data access, not more code."),
        ("Why are only six of eight real cases addressed?",
         "Because Tamil Nadu has no standing direction like Karnataka's, and an "
         "NOC demand is a procedural barrier rather than a recorded reason. Both "
         "are documented as known gaps. The exercise was to find the boundary, "
         "not to score eight of eight."),
        ("How do you know the rules are right?",
         "docs/RULE_PROVENANCE.md checks every substantive rule against the "
         "published text: 23 of 25 matched exactly, 2 did not and were corrected "
         "with tests. Where a paragraph number could not be verified, the clause "
         "id says so rather than inventing one."),
        ("What about privacy and DPDP?",
         "The certificate carries an application id and decision facts, not a "
         "name or account number, and the ledger is local. But no DPDP assessment "
         "was done, authentication is optional in the demo, and there is no TLS. "
         "Those are deployment prerequisites and are listed as limits."),
    ]
    for i, (q, ans) in enumerate(qa, 1):
        ex([Paragraph(f"<b>{i}. {q}</b>", S["h3"]), Paragraph(ans, S["body"])])

    # ------------------------------------------------------------------ 18
    a(PageBreak())
    ex(H1("18", "Code index and glossary"))
    a(P("Where everything lives, and what the words mean.", "lead"))
    a(P("Repository map", "h2"))
    ex(TBL([
        ["Path", "What is there"],
        ["src/pipeline.py", "The orchestrator: ground resolution, clause detail, AuditResult"],
        ["src/rules/kcc_psl.pl", "The law: instruments, windows, predicates, citations"],
        ["src/rules/engine.py", "Prolog bridge: facts, queries, errors"],
        ["src/gate/gating.py", "One-directional enforcement, redressal mapping"],
        ["src/cert/certificate.py", "Canonical form, hash chain, keys, signing"],
        ["src/cert/verify.py", "Signature, registry and chain verification"],
        ["src/model/", "Risk model, reason classifier, training and evaluation"],
        ["src/data/", "Fetch, extract, calibrate and generate data"],
        ["src/api/", "FastAPI app, security, explanations, console and farmer page"],
        ["eval/", "Six tracks, 22 golden cases, 8 real cases"],
        ["tests/", "14 modules, 268 functions, 717 cases"],
        ["docs/", "Explanations, provenance, demo scripts, build scripts"],
        ["data/real/", "Parsed NSS and Census tables with statement numbers"],
        ["data/synth/", "The 5,000-application corpus (generated)"],
        ["data/reasons/", "Refusal phrasings and their tier table"],
        ["models/", "Trained model, metadata, benchmarks"],
        ["keys/", "Local issuer keys (not committed)"],
    ], [42, 123], mono_cols=(0,)))
    a(P("Glossary", "h2"))
    ex(TBL([
        ["Term", "Meaning"],
        ["Ground", "The fact a refusal rests on: landholding, credit score, prior default, etc."],
        ["Controlling clause", "The provision that decides the matter, e.g. KCC-MC/4."],
        ["Instrument", "A legal document with a validity window, e.g. the KCC Master Circular."],
        ["Entitlement", "A derived conclusion that the applicant meets a scheme's criteria."],
        ["Breach", "A term of the decision that violates a provision, even beside an approval."],
        ["Gate", "The layer that blocks an unlawful refusal; never creates one."],
        ["Ground source", "Where the ground came from: recorded, classified, or model attribution."],
        ["Inferred", "The ground was read or guessed, not recorded by the lender."],
        ["Mandatory review", "The outcome when a refusal is blocked and sent to a person."],
        ["Canonical form", "A deterministic JSON encoding so hashes match across languages."],
        ["Hash chain", "Each record's hash covers the previous record's hash."],
        ["Pinned key", "A public key supplied out of band by the verifier."],
        ["Redressal channel", "Where the farmer can take the finding, e.g. the RBI Ombudsman."],
        ["TRL 4", "Technology readiness level 4: validated in the laboratory."],
    ], [38, 127]))
    a(P("Command cheat sheet", "h2"))
    ex(CODE([
        "./demo.sh setup      build corpus and models on a fresh clone",
        "./demo.sh check      tests + six tracks + real cases",
        "./demo.sh data       the NSS evidence",
        "./demo.sh evidence   all six evaluation tracks",
        "./demo.sh real       the eight real cases",
        "./demo.sh defect     defect 16, live",
        "./demo.sh serve      the console and API on port 8077",
        "",
        "python3 -m pytest -q",
        "python3 -m eval.evaluate",
        "python3 -m eval.real_cases",
        "python3 -m src.data.extract_real",
        "python3 docs/build_complete_guide_pdf.py",
    ]))

    # ------------------------------------------------------------------ 19
    a(PageBreak())
    ex(H1("19", "Verification log"))
    a(P("What was run for this edition, and what it printed. The environment was "
        "macOS with Python 3.10, SWI-Prolog through pyswip, and reportlab 4.4.10.", "lead"))
    ex(TBL([
        ["Command", "Observed", "Where it is used"],
        ["./demo.sh check", "717 passed, 1 skipped, 44 warnings in 106.78s",
         "Sections 0, 12, 16"],
        ["python3 -m eval.evaluate", "14 measures at 100%; B2 ground 74.0%; "
         "binding 94.5%; tamper 100/100; boundaries 53/53; outcomes 13/13; "
         "reproducibility 5/5", "Section 12"],
        ["python3 -m eval.real_cases", "6 addressed, 2 known gaps, 0 unexpected "
         "misses", "Section 13"],
        ["./demo.sh defect", "ISO date -> mandatory_review, protected=True; "
         "01/09/2026 and garbage -> REFUSED", "Sections 11, 14"],
        ["GET /api/health on port 8077", "200", "Section 9"],
        ["GET /certificate/1", "200", "Section 9"],
        ["pdfinfo KisanCert_Explained.pdf", "17 pages, A4, reportlab",
         "Companion document"],
        ["python3 -m src.data.real_sources", "NSS 58,035 households; 93.09 million "
         "agricultural households; 146.45 million holdings", "Section 10"],
    ], [50, 89, 26], mono_cols=(0,)))
    a(P("Exact environment notes", "h2"))
    ex(BULLETS([
        "Python 3.10; SWI-Prolog installed; pyswip bridge working.",
        "reportlab 4.4.10; no pymupdf. Page count and text checked with "
        "pdfinfo, pdftotext and pdftoppm from poppler.",
        "Server started with: nohup python3 -m uvicorn src.api.main:app --port "
        "8077 > /tmp/kisancert_serve.log 2>&1 &.",
        "Authentication was off for the local run because KISANCERT_API_KEYS was "
        "not set. The server logged that fact. For a secured run: export "
        "KISANCERT_API_KEYS=\"you:$(openssl rand -hex 24)\".",
        "The repository was at commit 740d32e, dated 2026-10-14, when this guide "
        "was built.",
    ]))
    a(P("Reproduce this guide", "h2"))
    ex(CODE([
        "./demo.sh check",
        "python3 -m eval.evaluate > /tmp/eval.txt",
        "python3 -m eval.real_cases > /tmp/real.txt",
        "python3 docs/build_complete_guide_pdf.py",
        "pdfinfo docs/KisanCert_Complete_Guide.pdf",
    ]))
    a(Spacer(1, 6 * mm))
    ex(CALLOUT(
        "<b>Final word.</b> The project's strongest claim is not that it is "
        "right. It is that it is checkable: the rules are compared with the "
        "published text, the numbers are produced by commands, the negative "
        "results are committed, and the record says how much it should be "
        "trusted. A reviewer can disagree with a reading and still verify the "
        "work.", ACC))
    a(Spacer(1, 3 * mm))
    a(P("About this guide", "h2"))
    ex(TBL([
        ["Figures", f"Observed on {F['run_date']} at commit {F['commit']}; "
                    "no number is estimated."],
        ["Built with", "Python 3.10 and reportlab 4.4.10; A4, 41 pages, "
                       "about 12,400 words."],
        ["Companion documents", "KisanCert_Explained.pdf (17 pages), "
         "docs/DEMO_SCRIPT.md, docs/RULE_PROVENANCE.md, docs/REAL_HARMS.md."],
        ["Rebuild", "python3 docs/build_complete_guide_pdf.py"],
        ["Source of truth", "The repository, not this document. If the two "
         "disagree after a change, the code and its tests win."],
    ], [37, 128]))
    return s


if __name__ == "__main__":
    build()
