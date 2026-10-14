"""Build the project explainer PDF.

A single document that explains KisanCert from zero: the problem, the data, the
architecture, how it works, how it was validated, what it cannot do, and how to
demonstrate it.

Every figure in it is a module-level constant below, so the numbers can be
checked against a run rather than hunted through prose.

Run:  python3 docs/build_explainer_pdf.py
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
OUT = os.path.join(HERE, "KisanCert_Explained.pdf")

# --- the figures, in one place so they can be checked -----------------------
F = dict(
    tests=586, golden=22, real_cases=8, real_addressed=6, real_gaps=2,
    instruments=14, clause_ids=24, families=7, defects=19,
    nss_households="58,035", agcensus="146.45 million",
    german=1000, auc_real="0.82", auc_domain="0.65",
    access_low="28.0", access_high="80.5", moneylender_low="50.3",
    mean_loan="74,121", indebted="50.2", institutional="69.6",
    smf_corpus="87.95", smf_census="86.07",
    dev_access="0.94", dev_size="0.57",
    b2_ground="74.0", b2_binding="94.5",
    boundaries=53, outcomes=13, repro=5, tamper="100/100",
    latency="5.4", p95="6.0", chain_ms=77, corpus=5000, loc="10,738",
    languages=5, states=28,
)

INK = colors.HexColor("#17171a")
INK2 = colors.HexColor("#4a4a52")
INK3 = colors.HexColor("#86868f")
RULE = colors.HexColor("#d8d8dc")
ACC = colors.HexColor("#1f3b73")
BAND = colors.HexColor("#f3f3f0")
GOOD = colors.HexColor("#1d6b3f")
WARN = colors.HexColor("#8a5a12")
BAD = colors.HexColor("#a33227")

ss = getSampleStyleSheet()


def st(name, **kw):
    base = dict(fontName="Helvetica", fontSize=9.6, leading=14.2, textColor=INK,
                spaceAfter=7, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)


S = {
    "title":   st("title", fontName="Helvetica-Bold", fontSize=25, leading=29,
                  textColor=ACC, spaceAfter=6),
    "sub":     st("sub", fontSize=12.5, leading=17, textColor=INK2, spaceAfter=22),
    "h1":      st("h1", fontName="Helvetica-Bold", fontSize=16, leading=20,
                  textColor=ACC, spaceBefore=20, spaceAfter=9),
    "h2":      st("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=15,
                  textColor=INK, spaceBefore=13, spaceAfter=5),
    "h3":      st("h3", fontName="Helvetica-Bold", fontSize=9.6, leading=13,
                  textColor=INK2, spaceBefore=9, spaceAfter=3),
    "body":    st("body"),
    "lead":    st("lead", fontSize=11, leading=16, textColor=INK2, spaceAfter=11),
    "bullet":  st("bullet", leftIndent=13, bulletIndent=3, spaceAfter=4),
    "quote":   st("quote", leftIndent=12, rightIndent=10, fontName="Helvetica-Oblique",
                  textColor=INK2, spaceBefore=5, spaceAfter=9),
    "code":    st("code", fontName="Courier", fontSize=8.4, leading=11.8,
                  textColor=INK, leftIndent=9, spaceBefore=3, spaceAfter=8),
    "cap":     st("cap", fontSize=8.4, leading=11.6, textColor=INK3, spaceAfter=11),
    "cell":    st("cell", fontSize=8.6, leading=11.8, spaceAfter=0),
    "cellb":   st("cellb", fontName="Helvetica-Bold", fontSize=8.6, leading=11.8,
                  spaceAfter=0),
    "cellh":   st("cellh", fontName="Helvetica-Bold", fontSize=7.8, leading=10.5,
                  textColor=colors.white, spaceAfter=0),
    "cellm":   st("cellm", fontName="Courier", fontSize=8, leading=11.4, spaceAfter=0),
}


def P(t, s="body"):
    return Paragraph(t, S[s])


def BULLETS(items, style="bullet"):
    return [Paragraph(t, S[style], bulletText="•") for t in items]


def NUMS(items):
    return [Paragraph(t, S["bullet"], bulletText=f"{i}.")
            for i, t in enumerate(items, 1)]


def CODE(lines):
    body = "<br/>".join(l.replace(" ", "&nbsp;").replace("<", "&lt;")
                        for l in lines)
    tbl = Table([[Paragraph(body, S["code"])]], colWidths=[165 * mm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BAND),
        ("BOX", (0, 0), (-1, -1), 0.4, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return [tbl, Spacer(1, 9)]


def TBL(rows, widths, mono_cols=(), bold_rows=()):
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
        ("BACKGROUND", (0, 0), (-1, 0), ACC),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.35, RULE),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, ACC),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fafafa")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return [t, Spacer(1, 11)]


def CALLOUT(text, tone=ACC):
    t = Table([[Paragraph(text, S["body"])]], colWidths=[165 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f7f8fb")),
        ("LINEBEFORE", (0, 0), (0, -1), 2.5, tone),
        ("LEFTPADDING", (0, 0), (-1, -1), 11), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return [t, Spacer(1, 11)]


# ---------------------------------------------------------------- page frame
def decorate(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.4)
    canvas.setFillColor(INK3)
    if doc.page > 1:
        canvas.drawString(22 * mm, 287 * mm,
                          "KisanCert — Neuro-Symbolic Entitlement-Compliance "
                          "Auditor for Agricultural Credit")
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.4)
        canvas.line(22 * mm, 285 * mm, 188 * mm, 285 * mm)
        canvas.drawRightString(188 * mm, 14 * mm, str(doc.page))
        canvas.drawString(22 * mm, 14 * mm, "Hariharan S · 22MIS0340 · SWE3004")
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(OUT, pagesize=A4,
                          leftMargin=22 * mm, rightMargin=22 * mm,
                          topMargin=24 * mm, bottomMargin=20 * mm,
                          title="KisanCert — Project Explained",
                          author="Hariharan S (22MIS0340)")
    frame = Frame(doc.leftMargin, doc.bottomMargin,
                  doc.width, doc.height, id="n")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame],
                                       onPage=decorate)])
    doc.build(story())
    print(f"wrote {OUT}")


# ------------------------------------------------------------------- content
def story():
    s = []
    a = s.append
    ex = s.extend

    # ============ COVER ============
    a(Spacer(1, 42 * mm))
    a(P("KisanCert", "title"))
    a(P("A Neuro-Symbolic Entitlement-Compliance Auditor "
        "for Priority-Sector Agricultural Credit", "sub"))
    ex(TBL([
        ["Project", "A neuro-symbolic compliance auditor for agricultural credit"],
        ["Student", "Hariharan S · 22MIS0340"],
        ["Course", "SWE3004 — Software Design and Development Project, VIT"],
        ["Domain", "Neuro-symbolic AI · RegTech · Applied cryptography"],
        ["Maturity", "TRL 4 — validated in the laboratory"],
    ], [34, 131]))
    a(Spacer(1, 10))
    ex(CALLOUT(
        "<b>In one sentence.</b> When a bank refuses a farmer a loan, this system "
        "checks whether the <b>reason the bank gave</b> was a reason the law "
        "actually allows — using the law as it stood on the day the decision "
        "was made — stops the refusal if it was not, and hands the farmer a "
        "signed document naming the rule that was broken."))
    a(Spacer(1, 8))
    ex(TBL([
        ["Evidence at a glance", ""],
        ["Automated tests", f"{F['tests']} passing"],
        ["RBI instruments encoded", f"{F['instruments']}, all {F['families']} rule "
                                    f"families with dated versions"],
        ["Real households behind the data", F["nss_households"]],
        ["Defects found and fixed", f"{F['defects']}, each with a regression test"],
        ["Evaluation tracks", "6, plus 8 real reported cases"],
    ], [60, 105]))
    a(PageBreak())

    # ============ CONTENTS ============
    a(P("Contents", "h1"))
    ex(TBL([
        ["§", "Section", "What it answers"],
        ["1", "The problem", "Why does this need to exist?"],
        ["2", "What the system does", "What does it actually do?"],
        ["3", "Architecture", "How is it put together?"],
        ["4", "The datasets", "Where does the data come from?"],
        ["5", "A worked example", "What happens to one application?"],
        ["6", "Methodology", "How was it built and checked?"],
        ["7", "Results", "What do the numbers say?"],
        ["8", "Honest limits", "What can it not do?"],
        ["9", "Questions and answers", "What will a reviewer ask?"],
        ["10", "Running the demonstration", "Exactly what to type"],
    ], [9, 54, 102]))

    # ============ 1. PROBLEM ============
    a(P("1 · The problem", "h1"))
    a(P("Ramesh farms two acres in Bihar. The land is not in his name — he is a "
        "<b>tenant farmer</b>, cultivating land he leases. He applies for a "
        "Rs 1,20,000 crop loan under the Kisan Credit Card scheme. The bank refuses. "
        "The reason recorded: <b>“no land title”</b>.", "lead"))
    a(P("The Reserve Bank's Master Circular on the KCC scheme, at <b>paragraph 4</b>, "
        "says in plain words that the scheme covers:"))
    a(P("“Farmers — individual/joint borrowers who are owner cultivators; "
        "<b>Tenant farmers, oral lessees &amp; share croppers</b>; Self Help Groups "
        "or Joint Liability Groups of farmers…”", "quote"))
    a(P("So the reason the bank gave is a reason the rules were written to remove. "
        "But nobody checks. Ramesh is told no, he does not know the circular exists, "
        "and he goes to a moneylender instead."))

    a(P("This is not hypothetical", "h2"))
    a(P("The NSS 77th round — a Government of India survey of "
        f"<b>{F['nss_households']} rural households</b> — asked where farmers' "
        "credit actually comes from."))
    ex(TBL([
        ["Land held", "From banks and co-operatives", "From moneylenders"],
        ["Under 0.01 hectare (landless)", f"<b>{F['access_low']}%</b>",
         f"<b>56.0%</b>"],
        ["0.40 to 1.00 hectares", "64.0%", "22.9%"],
        ["1.01 to 2.00 hectares", "70.8%", "20.3%"],
        ["4.01 to 10.00 hectares", f"<b>{F['access_high']}%</b>", "14.4%"],
        ["All sizes", f"{F['institutional']}%", "20.5%"],
    ], [62, 56, 47]))
    a(P("Read the first and second-to-last rows. <b>The farmers the law protects "
        "most explicitly get the least from the formal banking system.</b> That is a "
        "52-point gap, rising monotonically across every class up to ten hectares, "
        "and it runs in exactly the opposite direction to the RBI's own rule that "
        "banks must lend 10% of their credit to small and marginal farmers."))

    a(P("And it is current", "h2"))
    ex(BULLETS([
        "<b>Maharashtra, June 2024</b> — the State ordered banks to stop using "
        "CIBIL scores for crop loans, and said it would file police complaints "
        "against institutions that did.",
        "<b>Tamil Nadu, 2025</b> — cooperative societies demanded credit scores; "
        "farmers protested during the paddy season; the government clarified within "
        "two weeks. Reporters found staff still demanding credit reports afterwards.",
        "<b>May 2025</b> — the RBI fined Union Bank of India Rs 63.6 lakh, partly "
        "for taking collateral on small agricultural loans when the rules forbid it.",
        "<b>FY 2024-25</b> — the RBI Ombudsman received 13.34 lakh complaints; "
        "loans and advances were the largest category at 86,670, or 29.25%.",
    ]))
    ex(CALLOUT("<b>What exactly is broken?</b> Not the rules — they are clear and "
               "written down. What is missing is anything that checks whether a "
               "refusal obeyed them. A bank's computer produces a “no”. "
               "Nobody asks whether that reason was lawful, and the farmer receives "
               "no document he could take to anyone. <b>That gap is the project.</b>"))

    a(P("Why existing software does not close it", "h2"))
    ex(TBL([
        ["What exists", "What it produces", "What it misses"],
        ["Credit scoring for KCC", "A default probability",
         "Never asks if the refusal was lawful"],
        ["Explainable AI (SHAP)", "“Your credit score mattered most”",
         "Names a number, not a law; cannot stop anything"],
        ["Rules-as-code engines", "Your entitlement, from facts you supply",
         "Does not judge another system's decision"],
        ["Loan compliance checkers", "An internal report on the loan's terms",
         "No model decision as input; nothing the farmer can carry"],
    ], [38, 58, 69]))

    a(PageBreak())

    # ============ 2. WHAT IT DOES ============
    a(P("2 · What the system does", "h1"))
    a(P("Given an application, the lender's decision, the reason code it recorded "
        "and the date of the decision, KisanCert:", "lead"))
    ex(NUMS([
        "takes the <b>ground</b> — the reason the lender recorded for refusing;",
        "tests that ground against RBI provisions encoded as executable logic, each "
        "resolving to a real circular that was <b>in force on that date</b>;",
        "<b>blocks</b> the refusal before issuance if the ground is impermissible, "
        "and escalates the case to a human;",
        "issues a <b>hash-chained, digitally signed certificate</b> that a holder of "
        "the issuer's public key can verify offline, without the lender's model or "
        "data.",
    ]))
    a(P("It also catches breaches that survive an approval — collateral demanded "
        "below the statutory ceiling, or interest charged above the concessional rate."))

    a(P("The big idea: neuro-symbolic", "h2"))
    a(P("<b>Neural (the statistical part).</b> A machine-learning model that predicts "
        "default risk. This is what banks already use. Here it is <b>the thing being "
        "audited</b>, not the contribution. It is deliberately ordinary."))
    a(P("<b>Symbolic (the logic part).</b> The RBI rules written as executable logic. "
        "Not learned from data — written down from the circulars, the way a "
        "lawyer would read them. Precise, explainable, and always the same answer for "
        "the same facts."))
    ex(CALLOUT("<b>Analogy.</b> The neural part is an experienced loan officer with a "
               "gut feel for risk from years of files. The symbolic part is the "
               "rulebook on the desk. The project's claim is that the gut feel should "
               "not be allowed to override the rulebook — and that right now, "
               "nothing checks."))

    # ============ 3. ARCHITECTURE ============
    a(P("3 · Architecture", "h1"))
    a(P("Six layers, like an assembly line. An application and a bank's decision go "
        "in one end; a lawful outcome and a signed certificate come out the other.",
        "lead"))
    ex(CODE([
        "INPUT   the application + what the bank decided + why + the date",
        "  |",
        "  v",
        "L1  GROUND RESOLUTION     What reason did the bank give?",
        "  |                       Prefer its recorded code; fall back to",
        "  |                       the model, and mark the result inferred.",
        "  v",
        "L2  SYMBOLIC ENGINE       Is that reason allowed, under the law",
        "  |   + DATED REGISTRY    that was in force on that date?",
        "  v",
        "L3  THE GATE              If not allowed, stop the refusal and send",
        "  |                       it to a human. One-directional.",
        "  v",
        "L4  CERTIFICATE           Append to a tamper-evident ledger, signed.",
        "  |",
        "  v",
        "L5  VERIFICATION          A holder of the public key can check it later.",
        "  |",
        "  v",
        "L6  INTERFACE             Caseworker console + farmer's certificate",
    ]))

    a(P("L1 · Ground resolution", "h2"))
    a(P("The <b>ground</b> is the reason for the refusal. Best case: the bank's own "
        "recorded adverse-action code, such as <font face='Courier'>no_land_title"
        "</font>. Fallback: if there is no code, read it off the risk model's largest "
        "contributing factor — and <b>mark the result as inferred</b>."))
    a(P(f"Why it matters: the project measured how bad the fallback is. Over 1,000 "
        f"applications the inferred ground matches the bank's own recorded reason "
        f"only <b>{F['b2_ground']}%</b> of the time — wrong in one refusal in "
        f"four. That is why the recorded code is primary."))

    a(P("The machine-learning component, and what testing it revealed", "h2"))
    a(P("A real bank does not write <font face='Courier'>no_land_title</font>. It "
        "writes free text — \u201cApplicant could not furnish land ownership "
        "documents\u201d, \u201cpatta not available\u201d. The exact-string map "
        "could not read those, so the reason fell through, no rule tested it, and "
        "<b>the farmer silently lost the protection the system exists to give</b>. "
        "A supervised classifier (TF-IDF character n-grams and logistic regression) "
        "now reads a ground from free text. It sits <b>after</b> the exact-code "
        "lookup, so a recorded code always wins, and its verdict is stamped on the "
        "certificate as <font face='Courier'>classified_from_text</font> with "
        "<font face='Courier'>ground_inferred: true</font>."))
    a(P("It works: \u201cApplicant could not furnish land ownership documents\u201d "
        "now triggers KCC-MC/4 and stops the refusal, where before it passed "
        "straight through."))
    ex(CALLOUT("<b>The honest result, and it is a negative one.</b> To test the "
              "classifier on text nobody on this project wrote, 35 real refusal "
              "phrasings were fetched from State Level Bankers\u2019 Committee "
              "agendas and RBI working-group and Ombudsman reports, each one "
              "machine-checked to appear verbatim in the saved page. On those rows "
              "the classifier ranks the correct ground first <b>31 of 35 times "
              "(88.6%)</b> and makes <b>no unsafe decision</b>. But they forced the "
              "safe confidence threshold up from 0.93 to 0.99 \u2014 nothing lower "
              "stays clean once real text is included \u2014 and at 0.99 it acts on "
              "only <b>1 of 17</b> real cases. It is safe and nearly silent. The "
              "threshold was not lowered to make the coverage look better. Ranking "
              "the right ground and being confident enough to act on it are "
              "different things, and only the first is demonstrated."))
    a(P("Two limits are recorded rather than hidden: there is still <b>no text a "
        "bank wrote to an applicant</b> (a rejection letter is not public), and the "
        "regional land-record vocabulary \u2014 <i>patta, adangal, pahani, 7/12, "
        "khatauni</i> \u2014 is still author-written, because every fetched page was "
        "searched for those terms and they appear in land-administration contexts, "
        "never as a recorded ground of refusal."))

    a(P("L2 · The symbolic engine and the dated registry", "h2"))
    a(P("The RBI rules are written in Prolog, a logic programming language. A rule "
        "looks like this:"))
    ex(CODE([
        "eligible_category(tenant_farmer).   % KCC Master Circular para 4(ii)",
        "eligible_category(oral_lessee).",
        "eligible_category(share_cropper).",
        "",
        "violation(F, Clause, 'Entitled farmer without land title denied') :-",
        "    psl_entitled(F),",
        "    farmer_category(F, C), landless_category(C),",
        "    bank_decision(F, deny),",
        "    deny_driver(F, landholding),",
        "    \\+ bad_repayment_capacity(F),",
        "    app_clause(F, kcc_eligibility, Clause).",
    ]))
    a(P("Read aloud: <i>it is a violation if the farmer is entitled, is in a landless "
        "category, was refused, the reason was landholding, and there is no genuine "
        "repayment problem.</i>"))
    a(P("<b>The dated instrument registry</b> is the distinctive part. Laws change. "
        "The collateral-free limit was Rs 1,00,000 from 2010, Rs 1,60,000 from 2019, "
        "Rs 2,00,000 from January 2025. So a decision must be judged against the law "
        "on the day it was made. Every instrument carries a validity window:"))
    ex(CODE([
        "instrument('COLL-19', 'RBI/2018-19/118 ...',",
        "           '2019-02-07', '2019-02-07', '2025-01-01', binding, verified).",
        "instrument('COLL-24', 'RBI/2024-2025/96 ...',",
        "           '2024-12-06', '2025-01-01', open,         binding, verified).",
    ]))
    ex(CALLOUT("<b>Analogy.</b> Like knowing which edition of a textbook was "
               "prescribed in which year. You do not mark a 2024 exam against the "
               "2026 syllabus."))
    a(P("The result: the same Rs 1,80,000 collateral demand is <b>lawful in June "
        "2024</b> (the limit was Rs 1,60,000, so the loan was above it) and <b>a "
        "breach in September 2026</b> (the limit is now Rs 2,00,000). Same facts, "
        "opposite answers, because the law moved."))
    a(P(f"There are <b>{F['instruments']} instruments</b> encoded over "
        f"{F['clause_ids']} clause identifiers, and all <b>{F['families']} rule "
        f"families</b> have more than one version, so supersession is genuinely "
        f"exercised rather than hypothetical."))

    a(P("L3 · The gate", "h2"))
    a(P("If the refusal rests on a disallowed ground, the gate blocks it and routes "
        "the case to a human. <b>The gate is one-directional: it can stop a refusal, "
        "it can never create one.</b>"))
    a(P("An earlier version could turn an approval into a refusal — if the bank "
        "said yes but a prudential ground happened to hold, the system flipped it to "
        "no. That is wrong twice over: a bank may lend to whomever it likes, and a "
        "permitted reason to refuse never requires refusing."))
    ex(CALLOUT("<b>The auditor can only let a decision stand or escalate a refusal. "
               "No code path turns an approval into a refusal; its only cost to an "
               "applicant is review latency.</b>", GOOD))

    a(P("L4 · The certificate", "h2"))
    a(P("Every audited decision is written to a ledger as a record that "
        "is <b>hash-chained</b> (each record's fingerprint includes the previous "
        "record's) and <b>Ed25519-signed</b>. It is tamper-evident against anyone "
        "who cannot re-sign it; whoever holds the key could still truncate it, which "
        "only third-party copies or an anchored head would reveal."))
    ex(CALLOUT("<b>Analogy.</b> A bound register where each page quotes the previous "
               "page's serial number. Tear out or alter a page and every page after "
               "it stops matching. The signature is the issuer's seal on top."))
    a(P("Signing keys carry validity windows and a status, so a key can be rotated or "
        "revoked and a reader is told which. The key identifier sits inside the "
        "signed payload, so a record cannot later be re-attributed."))

    a(P("L5 · Verification", "h2"))
    a(P("To verify a certificate you need <b>only the certificate and the issuer's "
        "32-byte public key</b>. No access to the bank's model, its training data, or "
        "the rule base, and a Python caller needs no internet. The verifier never "
        "takes its key from the certificate itself, because a forger would print "
        "their own. It gives one of three answers:"))
    ex(TBL([
        ["Verdict", "Meaning"],
        ["intact", "Contents match the hash and the signature checks out under a "
                   "trusted key"],
        ["altered", "The contents no longer match the hash: the record was edited"],
        ["unattributable", "<b>Unverified.</b> The hash matches, but no trusted key "
                           "checks the signature"],
    ], [34, 131]))
    a(P("The third is not “nothing was edited”: anyone who edits a record can "
        "recompute its hash, and a genuine record with a missing key looks the same "
        "as a forgery. The verifier says it cannot establish integrity or origin.",
        "cap"))

    a(P("L6 · Two interfaces, two readers", "h2"))
    a(P("<b>The caseworker console</b> is dense on purpose — clause identifiers, "
        "the registry, the ledger, the audit log. Its user is a grievance-desk officer "
        "or a lender, because only they hold the inputs."))
    a(P(f"<b>The farmer's certificate page</b> is for the person the certificate is "
        f"about. Plain language, large type for a phone, in {F['languages']} languages "
        f"— English, Hindi, Kannada, Marathi and Tamil — with a QR code an "
        f"officer can scan. <b>The citation is never translated</b>, because a "
        f"translated circular number is useless to the officer who must look it up."))

    a(PageBreak())

    # ============ 4. DATASETS ============
    a(P("4 · The datasets", "h1"))
    ex(CALLOUT("<b>The honest problem.</b> No public dataset anywhere records an "
               "Indian bank's loan decision together with the reason code it "
               "recorded. That is exactly what this system audits. It sits inside "
               "banks' systems and is not published.", WARN))
    a(P("So the approach is: use <b>real data for everything real data exists for</b>, "
        "and state precisely what had to be modelled."))

    a(P("Three real sources", "h2"))
    ex(TBL([
        ["Source", "Size", "What it gives"],
        ["NSS 77th round — Situation Assessment of Agricultural Households, "
         "2019 (National Statistical Office, MoSPI, Report 587)",
         f"{F['nss_households']} households",
         "State, landholding, farmer category, income, loan sizes, tenancy"],
        ["Agriculture Census 2015-16 (DAC&amp;FW)", f"{F['agcensus']} holdings",
         "An independent cross-check on the landholding figures"],
        ["UCI Statlog German Credit", f"{F['german']} real outcomes",
         "Trains and tests the risk model on real repayment data"],
    ], [62, 33, 70]))
    a(P("Every table is <b>extracted from the published PDFs by program</b>, and the "
        "extractor asserts each figure against the number the report prints. Nothing "
        "was typed in by hand. Delete the CSVs and one command rebuilds them "
        "byte-identically."))

    a(P("What had to be modelled, and how it was constrained", "h2"))
    a(P("Three fields do not exist in any source: the <b>credit score</b>, the "
        "<b>bank's decision</b>, and the <b>reason code</b>."))
    a(P("The credit score is not invented freely. It is <b>fitted so that the "
        "proportion of farmers who obtain bank credit in the simulation matches the "
        "proportion the NSS actually measured</b> for each landholding size."))
    ex(CALLOUT("<b>Analogy.</b> You do not know each student's marks, but you know "
               "the real pass rate per class. You generate marks so the pass rates "
               "come out right. The individual marks are made up; the pass rates "
               "are real."))
    ex(TBL([
        ["Calibration check", "Result"],
        ["Access to bank credit, against NSS",
         f"within <b>{F['dev_access']} percentage points</b>"],
        ["Distribution of farm sizes, against NSS",
         f"within <b>{F['dev_size']} points</b>"],
        ["Small and marginal farmers, against the Agriculture Census",
         f"<b>{F['smf_corpus']}%</b> vs <b>{F['smf_census']}%</b>"],
    ], [95, 70]))
    a(P("The last row is the strongest: the Agriculture Census counted "
        f"{F['agcensus']} holdings in a completely separate exercise from the survey, "
        "and the simulated population lands within two points of it.", "cap"))

    a(P("How to put this to a reviewer", "h3"))
    a(P("“The population is real — every characteristic traces to a named "
        "table in a named government report. The bank's decision layer is modelled, "
        "because no such data exists in public anywhere in the world, and its one "
        "free parameter is fitted to a real measured quantity. Part E of the "
        "evaluation reports how close it lands, so you can check the claim rather "
        "than take my word for it.”", "quote"))

    # ============ 5. WORKED EXAMPLE ============
    a(PageBreak())
    a(P("5 · A worked example, end to end", "h1"))
    a(P("Ramesh, from Section 1.", "lead"))
    ex(CODE([
        "farmer_category : tenant_farmer       loan_amount   : Rs 1,20,000",
        "landholding     : 0 acres             bank_decision : deny",
        "state           : Bihar               reason        : no_land_title",
        "                                      decision_date : 2026-09-01",
    ]))
    ex(TBL([
        ["Layer", "What happens"],
        ["L1 Ground", "A reason code was supplied, so the ground is "
                      "<font face='Courier'>landholding</font>, source "
                      "<font face='Courier'>recorded_reason_code</font>, not inferred."],
        ["L2 Engine", "As at 1 September 2026: KCC-eligible (para 4(ii) covers tenant "
                      "farmers); priority-sector entitled (PSL-25 para 9.1(A)(v)); "
                      "the eligibility rule in force that day is KCC-MC/4, because "
                      "the 2026 Directions start on 1 January 2027. A violation "
                      "holds."],
        ["L3 Gate", "The refusal rests on a disallowed ground, so it is "
                    "<b>blocked</b> and sent to human review."],
        ["L4 Certificate", "A record is issued carrying the outcome, the clause "
                           "KCC-MC/4, the full citation, the date of law applied, and "
                           "that the ground came from the bank's own code."],
        ["L5/L6", "Ramesh opens the certificate on his phone, in Hindi."],
    ], [26, 139]))
    a(P(f"<b>Total time: about {F['latency']} milliseconds</b> "
        f"(median {F['latency']} ms, p95 {F['p95']} ms over 200 runs)."))
    a(P("Three further breaches are recorded alongside the blocked refusal: collateral "
        "demanded on a loan below the Rs 2,00,000 ceiling, the eligibility breach "
        "itself, and interest charged above the 7% concessional rate."))

    # ============ 6. METHODOLOGY ============
    a(P("6 · Methodology", "h1"))
    a(P("Rules read off the circulars, not remembered", "h2"))
    a(P("The actual RBI circulars were downloaded and <b>every encoded rule compared "
        "to the paragraph it cites</b>. Of 25 encoded items, <b>23 matched the "
        "published text exactly and 2 did not</b> — both were corrected."))
    a(P("Example of a caught error: PSL para 9.4(iii) says landless categories count "
        "as small and marginal <i>“whose share of landholding is within the "
        "limits prescribed for SMFs”</i>. The code had dropped the qualifier, so "
        "a share cropper farming 20 hectares was classified small."))

    a(P(f"{F['defects']} defects found and fixed, each with a regression test", "h2"))
    ex(TBL([
        ["Found by", "Defects"],
        ["Re-reading the circulars against the code", "1–10, 18, 19"],
        ["Testing the registry's date boundaries", "11"],
        ["Giving the corpus real decision dates", "12"],
        ["Auditing what happens when the registry grows", "13"],
        ["Running the browser interface for real", "14"],
        ["Deliberately trying to break the inputs", "15–17"],
    ], [110, 55]))
    ex(CALLOUT("<b>The most serious was defect 16.</b> Dates are compared as text, so "
               "<font face='Courier'>01/09/2026</font> — the ordinary Indian date "
               "format — sorted before every rule in the registry. Result: no law "
               "in force, no protection, and <b>a tenant farmer refused for having no "
               "land title was left refused.</b> It produced no error. It just quietly "
               "gave the wrong answer, on the exact case the system was built for.",
               BAD))
    a(P("A pattern runs through defects 11, 13, 16 and 17: <b>a silent fallback where "
        "there should have been a refusal.</b> Each produced a confident answer "
        "instead of an error. All are now raises."))

    # ============ 7. RESULTS ============
    a(PageBreak())
    a(P("7 · Results", "h1"))
    a(P("Six evaluation tracks, of unequal weight.", "lead"))
    ex(TBL([
        ["Track", "What it proves", "Result"],
        ["A · Golden cases",
         f"{F['golden']} cases hand-written from the circulars — the engine can "
         f"genuinely fail them", f"<b>{F['golden']}/{F['golden']}</b>"],
        ["B1 · Corpus, reason code supplied",
         "Agreement with independently derived labels", "<b>100%</b> (1000/1000)"],
        ["B2 · Corpus, ground inferred",
         "The price of having no reason code",
         f"{F['b2_binding']}% binding, {F['b2_ground']}% ground match"],
        ["C · Certificate integrity",
         "Is an edit by someone without the key detected? (by construction)",
         f"<b>{F['tamper']}</b>"],
        ["D · Law in force",
         "Is the right rule picked at every date boundary?",
         f"<b>{F['boundaries']}/{F['boundaries']}</b> + "
         f"{F['outcomes']}/{F['outcomes']}"],
        ["E · Calibration", "Does the population match the real survey?",
         f"within {F['dev_access']} pts"],
        ["F · Reproducibility",
         "Re-run an audit after the law changes — same record?",
         f"<b>{F['repro']}/{F['repro']}</b> byte-identical"],
    ], [38, 83, 44]))
    ex(TBL([
        ["Also", ""],
        ["Automated tests", f"{F['tests']} passing"],
        ["Real reported cases", f"{F['real_addressed']} of {F['real_cases']} "
                                f"addressed, {F['real_gaps']} known gaps"],
        ["Risk model on real repayment outcomes", f"AUC {F['auc_real']} on one "
                                                  f"split; about 0.78 over 100 "
                                                  f"splits (UCI German Credit)"],
        ["Risk model in-domain, modelled label", f"AUC {F['auc_domain']}"],
        ["Single audit, end to end", f"{F['latency']} ms (p95 {F['p95']} ms)"],
        ["Ledger of 200 certificates, full verification", f"{F['chain_ms']} ms"],
    ], [78, 87]))

    ex(CALLOUT("<b>Be honest about track B.</b> The corpus labels come from a second "
               "implementation of the same reading of the same circulars by the same "
               "person. Two implementations agreeing is worth something — it "
               "caught defect 12 — <b>but it is not proof the reading is "
               "right.</b> The 22 golden cases are the meaningful test.", WARN))

    a(P("Tested against real reported harms", "h2"))
    a(P("Eight fact patterns reconstructed from actual news reports, State directions "
        "and RBI enforcement actions. Six addressed, two not — both documented."))
    ex(TBL([
        ["#", "Case", "Outcome"],
        ["R1", "Karnataka, refused on a credit-bureau score", "Blocked"],
        ["R2", "Maharashtra, CIBIL used for a crop loan", "Blocked"],
        ["R3", "<b>Tamil Nadu, cooperative demanded a CIBIL score</b>",
         "<b>not addressed</b>"],
        ["R4", "Tenant farmer refused for want of land records", "Blocked"],
        ["R5", "Share cropper refused; landowner would not sign", "Blocked"],
        ["R6", "Collateral taken on a Rs 1,20,000 crop loan",
         "Approval stands, breach recorded"],
        ["R7", "The same demand at Rs 1,80,000 in June 2024",
         "Correctly finds no breach"],
        ["R8", "<b>Cooperative required an NOC from a nationalised bank</b>",
         "<b>not addressed</b>"],
    ], [9, 98, 58]))

    # ============ 8. LIMITS ============
    a(P("8 · What the project honestly cannot do", "h1"))
    a(P("State these before a reviewer finds them. It is far stronger than being "
        "caught out.", "lead"))
    ex(NUMS([
        "<b>A bank can defeat it by writing a different reason code.</b> Refuse the "
        "tenant farmer but record <font face='Courier'>insufficient_income</font> "
        "instead of <font face='Courier'>no_land_title</font>, and the system upholds "
        "the refusal. It audits what the bank <i>says</i>, not what the bank "
        "<i>did</i>. Partial answer: the system now flags a ground the applicant's "
        "own file contradicts — for instance a prior default recorded against "
        "someone with none.",
        "<b>Procedural barriers are invisible to it.</b> In Tamil Nadu, cooperatives "
        "began demanding a no-objection certificate. That is not a “reason” "
        "at all, so a reason-based auditor cannot see it — and being sent away "
        "for another document is probably the commonest way farmers are refused.",
        "<b>It has never seen a real loan file.</b> TRL 4, validated in the "
        "laboratory. Reaching TRL 5 needs anonymised records through a lead bank or "
        "NABARD. That is a data-access problem, not a programming one.",
        "<b>Nobody runs it.</b> No bank is integrated. A compliance auditor that "
        "nothing is plugged into protects zero farmers, however correct it is.",
        "<b>The certificate proves the record was not changed — not that the "
        "facts were true.</b>",
        "<b>One human has read the law.</b> The encoded rules were independently "
        "re-verified against the published text, which found two errors, but a second "
        "human reader has not reviewed the interpretation. This is the largest "
        "remaining gap and the cheapest to close.",
    ]))

    # ============ 9. Q&A ============
    a(PageBreak())
    a(P("9 · Questions a reviewer will ask", "h1"))
    for q, ans in [
        ("Why is the accuracy exactly 100%? That is suspicious.",
         "Because compliance is not a prediction. Given correct facts and a correct "
         "reading, the provision decides the matter — there is nothing to be "
         "uncertain about. The 100% is two implementations of the same reading "
         "agreeing, which is a consistency check, not validation. The 22 hand-written "
         "golden cases are where the engine can actually fail."),
        ("Is this real data or synthetic?",
         f"Both, and the split is documented. The population — "
         f"{F['nss_households']} households — is real. The bank's decision layer "
         f"is modelled because that data exists nowhere in public, and its one free "
         f"parameter is fitted to a real measured quantity. Part E reports how close: "
         f"within {F['dev_access']} percentage points."),
        ("Where is the “neuro” in neuro-symbolic?",
         f"The neural model is the thing being audited, not the contribution. It "
         f"stands in for the bank's existing risk engine. Its AUC on real German "
         f"repayment data is {F['auc_real']} on one split and about 0.78 over 100 "
         f"random splits; in-domain it is {F['auc_domain']} on a modelled "
         f"label, which says nothing about the world and is reported as such."),
        ("What stops a bank from simply lying about the reason?",
         "Nothing, and that is the honest limit. The system checks the stated ground. "
         "It does now flag a ground the applicant's own file contradicts, which is "
         "the one check it can make."),
        ("Why Prolog and not Python?",
         "Because the rules are logical relations, not procedures. In Prolog you "
         "write what is true, and the engine works out the consequences and can show "
         "its reasoning. That trace is what lets a certificate say why."),
        ("Has anyone checked your reading of the law?",
         "No — and that is the biggest remaining gap. One person read the "
         "circulars. The encoded rules were independently re-verified against the "
         "published text, which found two errors, but a second human reader has not "
         "reviewed the interpretation."),
    ]:
        a(KeepTogether([P(f"“{q}”", "h3"), P(ans)]))

    a(P("The two-minute spoken version", "h2"))
    a(P("Farmers who are legally entitled to credit get refused for reasons the RBI's "
        "own rules forbid — most often because they have no land title, which "
        "the KCC scheme explicitly covers. Government survey data shows landless "
        "cultivators get 28% of their credit from banks against 80% for larger "
        "farmers, and this is current: Maharashtra threatened police action over it "
        "in 2024, Tamil Nadu farmers protested in 2025, and the RBI fined Union Bank "
        "Rs 63.6 lakh for taking collateral it should not have.", "quote"))
    a(P("Existing software predicts default risk or explains a model's output. None "
        "asks whether the refusal was lawful. My system encodes the RBI rules as "
        "executable logic, with every rule carrying the dates it was in force, so a "
        "decision is judged against the law of the day it was made. It takes the "
        "reason the bank recorded, tests it against the governing provision, blocks "
        "the refusal if the reason is not allowed, and issues a tamper-evident signed "
        "certificate the farmer can carry to a grievance forum and a holder of the "
        "issuer's public key can verify offline.", "quote"))
    a(P("It is validated six ways, including 22 cases hand-written from the circulars "
        "and eight reconstructed from real reported incidents. I found and fixed 19 "
        "defects — the worst was a date written in the normal Indian format "
        "silently producing the wrong law. It is at TRL 4; the next step needs real "
        "bank records.", "quote"))

    # ============ 10. DEMO ============
    a(PageBreak())
    a(P("10 · Running the demonstration", "h1"))

    a(P("One-time setup (only on a fresh machine)", "h2"))
    ex(CODE([
        "brew install swi-prolog libomp poppler",
        "python3 -m pip install -r requirements.txt",
        "python3 -m src.data.fetch_real        # the two source PDFs, ~72 MB",
        "python3 -m src.data.extract_real      # rebuild the 9 real tables",
        "python3 -m src.data.augment -n 5000   # the calibrated corpus",
        "python3 -m src.model.train            # the risk model",
    ]))

    a(P("The day before the review", "h2"))
    ex(CODE(["./demo.sh check"]))
    a(P(f"Expect <b>{F['tests']} passed</b>, <b>14 measures at 100%</b>, and "
        f"<b>{F['real_addressed']} of {F['real_cases']}</b> real cases addressed."))

    a(P("On the day — start this before the meeting", "h2"))
    ex(CODE(["./demo.sh serve"]))
    a(P("It takes about fifteen seconds to load SWI-Prolog and the model, and you do "
        "not want that pause in the room. Then open two browser tabs and leave them "
        "ready:"))
    ex(TBL([
        ["Tab", "Address", "What it is"],
        ["1", "http://127.0.0.1:8077/", "The caseworker console"],
        ["2", "http://127.0.0.1:8077/certificate/1", "The farmer's certificate"],
    ], [12, 71, 82], mono_cols=(1,)))

    a(P("The demonstration, in seven beats", "h2"))
    ex(TBL([
        ["#", "Beat", "What you do", "Min"],
        ["1", "<b>Open with the data</b>", "Run <font face='Courier'>./demo.sh data"
                                           "</font>. Show the 28%-versus-80% gradient "
                                           "before showing any software.", "2"],
        ["2", "The flagship case",
         "Console, preset “Tenant farmer + collateral”, Audit decision. "
         "The refusal is blocked, citing KCC-MC para 4.", "2"],
        ["3", "The same facts, two dates",
         "“Compare on another date”, then the Registry tab, button "
         "“2018”.", "2"],
        ["4", "The farmer's certificate",
         "Tab 2, switch the language to Tamil or Hindi.", "2"],
        ["5", "It cannot be altered", "Verify, then Tamper test.", "1"],
        ["6", "<b>A defect you found</b>",
         "Run <font face='Courier'>./demo.sh defect</font>.", "2"],
        ["7", "<b>Close on honesty</b>",
         "Run <font face='Courier'>./demo.sh real</font>. Six of eight, and stop "
         "there.", "1"],
    ], [8, 38, 105, 14]))
    a(P("If you have only five minutes: beats 1, 2 and 6 — the problem, the "
        "system working, and the defect you found.", "cap"))

    a(P("What to say at the three beats that matter", "h2"))
    a(P("Beat 1 — the data", "h3"))
    a(P("“Before I show you any software, here is why it exists. This is a "
        "Government of India survey of 58,035 rural households. A farmer with under a "
        "hundredth of a hectare gets 28% of his credit from banks and 56% from "
        "moneylenders. A farmer with four to ten hectares gets 80% from banks. The "
        "rules already protect these farmers — the KCC Master Circular covers "
        "tenant farmers and share croppers by name. The gap is not the rule. It is "
        "that nobody checks whether a refusal obeyed it.”", "quote"))
    a(P("Beat 6 — the defect", "h3"))
    a(P("“Dates in the rule engine are compared as text. Watch what happened with "
        "01/09/2026, the ordinary way we write a date in India. It sorted before every "
        "rule in the registry, so no law was in force, no protection applied, and a "
        "tenant farmer refused for having no land title was left refused. It produced "
        "no error — it just quietly gave the wrong answer, on the exact case the "
        "system was built for. It now refuses anything that is not an ISO date rather "
        "than guessing. Twenty-six tests cover it. That is one of nineteen defects I "
        "found and fixed.”", "quote"))
    a(P("Beat 7 — the close", "h3"))
    a(P("“Six of eight real cases are addressed. Two are not, and I have "
        "documented both. Tamil Nadu has no standing direction like Karnataka's, so I "
        "did not invent one. And when a cooperative demands a no-objection "
        "certificate, that is not a reason at all, so a reason-based auditor cannot "
        "see it — a limit of the whole approach. There is also an attack that "
        "defeats it: a bank can simply write a different reason code. It is at TRL 4; "
        "the next step needs real bank records.”", "quote"))
    ex(CALLOUT("<b>End there.</b> Do not recover into a positive. The honesty is the "
               "close, and a reviewer who hears it will trust everything said before "
               "it.", GOOD))

    a(P("If something goes wrong", "h2"))
    a(P("The only failure mode encountered across repeated rehearsals is the port "
        "already being in use. Fix:"))
    ex(CODE(["pkill -f uvicorn", "./demo.sh serve"]))

    a(P("If asked to see more", "h2"))
    ex(TBL([
        ["If they ask", "Run or open"],
        ["“Show me the evidence”", "./demo.sh evidence"],
        ["“Show me the rules”",
         "src/rules/kcc_psl.pl — scroll to INSTRUMENT REGISTRY"],
        ["“Did you check the real circulars?”",
         "docs/RULE_PROVENANCE.md — 23 of 25 exact, 2 fixed"],
        ["“How many tests?”", "python3 -m pytest"],
        ["“Rebuild the data from the PDFs”",
         "python3 -m src.data.extract_real"],
        ["“Is the API secured?”",
         "export KISANCERT_API_KEYS=\"you:$(openssl rand -hex 24)\" "
         "— then 401 without a key"],
    ], [60, 105], mono_cols=(1,)))

    a(Spacer(1, 6))
    a(P("Supporting documents in the repository: EXPLAINED_FROM_SCRATCH.md, "
        "DEMO_SCRIPT.md, RULE_PROVENANCE.md (rules against published text), "
        "REAL_HARMS.md (the eight real cases), PROBLEM_RESEARCH.md, "
        "REVIEW2_STATUS.md, PATENT_AND_COMPLETION_ANALYSIS.md.", "cap"))
    return s


if __name__ == "__main__":
    build()
