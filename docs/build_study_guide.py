# -*- coding: utf-8 -*-
"""Review-2 study guide: everything needed to present the project."""
import os
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, "KisanCert_Review2_StudyGuide.pdf")

INK    = colors.HexColor("#15201a")
MUTED  = colors.HexColor("#5a6b61")
GREEN  = colors.HexColor("#1b4332")
GREEN2 = colors.HexColor("#2d6a4f")
EARTH  = colors.HexColor("#8b5e34")
RED    = colors.HexColor("#8f2f26")
RULE   = colors.HexColor("#d3ded6")
BAND   = colors.HexColor("#eef4ef")
CODEBG = colors.HexColor("#f3f5f3")

S = {}
def st(name, **kw):
    base = dict(fontName="Helvetica", fontSize=9.7, leading=14.0, textColor=INK,
                spaceAfter=7, alignment=TA_LEFT)
    base.update(kw)
    S[name] = ParagraphStyle(name, **base)

st("body", alignment=TA_JUSTIFY)
st("lead", fontSize=11, leading=16, textColor=INK, alignment=TA_JUSTIFY, spaceAfter=10)
st("h1", fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=GREEN,
   spaceBefore=16, spaceAfter=9)
st("h2", fontName="Helvetica-Bold", fontSize=12.5, leading=16, textColor=GREEN2,
   spaceBefore=13, spaceAfter=6)
st("h3", fontName="Helvetica-Bold", fontSize=10.4, leading=14, textColor=INK,
   spaceBefore=9, spaceAfter=4)
st("say", fontName="Helvetica-Oblique", fontSize=10, leading=15, textColor=GREEN,
   leftIndent=9, spaceAfter=8, alignment=TA_JUSTIFY)
st("bullet", leftIndent=13, bulletIndent=3, spaceAfter=4)
st("code", fontName="Courier", fontSize=8.1, leading=11.0, textColor=INK, spaceAfter=0)
st("cap", fontSize=8.4, leading=11.5, textColor=MUTED, spaceAfter=8)
st("tiny", fontSize=8.2, leading=11, textColor=MUTED, spaceAfter=4)
st("cover1", fontName="Helvetica-Bold", fontSize=27, leading=32, textColor=GREEN,
   alignment=TA_CENTER, spaceAfter=5)
st("cover2", fontSize=12.5, leading=17, textColor=MUTED, alignment=TA_CENTER,
   spaceAfter=4)

def P(t, s="body"): return Paragraph(t, S[s])
def BUL(items, style="bullet"):
    return [Paragraph(t, S[style], bulletText="•") for t in items]
def NUM(items):
    return [Paragraph(t, S["bullet"], bulletText=f"{i}.")
            for i, t in enumerate(items, 1)]

def CODE(lines, bg=CODEBG):
    body = "<br/>".join(l.replace("&","&amp;").replace("<","&lt;").replace(" ","&nbsp;")
                        for l in lines)
    t = Table([[Paragraph(body, S["code"])]], colWidths=[165*mm])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),bg),
                           ("BOX",(0,0),(-1,-1),0.5,RULE),
                           ("LEFTPADDING",(0,0),(-1,-1),9),
                           ("RIGHTPADDING",(0,0),(-1,-1),9),
                           ("TOPPADDING",(0,0),(-1,-1),7),
                           ("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    return [t, Spacer(1, 9)]

def TBL(rows, widths, head=True, size=8.8):
    data = []
    for r, row in enumerate(rows):
        out = []
        for cell in row:
            sty = ParagraphStyle(f"c{r}", parent=S["body"], fontSize=size,
                                 leading=size*1.42, spaceAfter=0,
                                 alignment=TA_LEFT,
                                 textColor=colors.white if (head and r==0) else INK,
                                 fontName="Helvetica-Bold" if (head and r==0) else "Helvetica")
            out.append(Paragraph(str(cell), sty))
        data.append(out)
    t = Table(data, colWidths=[w*mm for w in widths], repeatRows=1 if head else 0)
    style = [("VALIGN",(0,0),(-1,-1),"TOP"),
             ("GRID",(0,0),(-1,-1),0.4,RULE),
             ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
             ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]
    if head:
        style += [("BACKGROUND",(0,0),(-1,0),GREEN)]
    for r in range(1, len(rows)):
        if r % 2 == 0:
            style.append(("BACKGROUND",(0,r),(-1,r),BAND))
    t.setStyle(TableStyle(style))
    return [t, Spacer(1, 10)]

def SAY(text):
    t = Table([[Paragraph(text, S["say"])]], colWidths=[165*mm])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),BAND),
                           ("LINEBEFORE",(0,0),(0,-1),2.2,GREEN2),
                           ("LEFTPADDING",(0,0),(-1,-1),11),
                           ("RIGHTPADDING",(0,0),(-1,-1),10),
                           ("TOPPADDING",(0,0),(-1,-1),8),
                           ("BOTTOMPADDING",(0,0),(-1,-1),8)]))
    return [t, Spacer(1, 9)]

def WARN(text, tone=EARTH):
    t = Table([[Paragraph(text, S["body"])]], colWidths=[165*mm])
    t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#fbf6ee")),
                           ("LINEBEFORE",(0,0),(0,-1),2.2,tone),
                           ("LEFTPADDING",(0,0),(-1,-1),11),
                           ("RIGHTPADDING",(0,0),(-1,-1),10),
                           ("TOPPADDING",(0,0),(-1,-1),8),
                           ("BOTTOMPADDING",(0,0),(-1,-1),8)]))
    return [t, Spacer(1, 9)]

def decorate(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(RULE); canvas.setLineWidth(0.5)
    canvas.line(22*mm, 16*mm, 188*mm, 16*mm)
    canvas.setFont("Helvetica", 7.6); canvas.setFillColor(MUTED)
    canvas.drawString(22*mm, 11.5*mm, "KisanCert  ·  Review-2 study guide  ·  22MIS0340")
    canvas.drawRightString(188*mm, 11.5*mm, str(doc.page))
    canvas.restoreState()

def build(story):
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=22*mm, rightMargin=22*mm,
                          topMargin=20*mm, bottomMargin=22*mm,
                          title="KisanCert - Review 2 study guide",
                          author="Hariharan S 22MIS0340")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="n")
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=decorate)])
    doc.build(story)
s = []
a  = s.append
ex = s.extend

# ------------------------------- COVER ------------------------------------
ex([Spacer(1, 46*mm),
    P("KisanCert", "cover1"),
    P("Everything you need to present it", "cover2"),
    Spacer(1, 5*mm)])
ex([Table([[""]], colWidths=[40*mm], rowHeights=[1.6],
          style=TableStyle([("BACKGROUND",(0,0),(-1,-1),EARTH)]))])
ex([Spacer(1, 8*mm),
    P("SWE3004 Software Design and Development Project &nbsp;·&nbsp; Review 2", "cover2"),
    P("Hariharan S &nbsp;·&nbsp; 22MIS0340 &nbsp;·&nbsp; Guide: Dr. Priya V", "cover2"),
    Spacer(1, 22*mm)])
ex(TBL([["Part", "What it covers", "Read it"],
        ["A", "The story — the one paragraph everything hangs off", "Memorise"],
        ["B", "Vocabulary you must be able to define", "Memorise"],
        ["C", "The notebook, cell by cell (29 cells)", "Study"],
        ["D", "The website demo, click by click", "Study"],
        ["E", "Questions you will be asked, and the answers", "Read aloud"],
        ["F", "Tonight, and the morning checklist", "Follow"]],
       [14, 118, 32]))
ex([Spacer(1, 10*mm)])
ex(WARN("<b>If you read only one thing, read Part A.</b> You can present from that "
        "paragraph alone. Everything after it is detail that supports it."))
a(PageBreak())

# ------------------------------- PART A -----------------------------------
a(P("Part A · The story", "h1"))
a(P("Say this at the start, and come back to it at the end. It is the whole project.",
    "lead"))
ex(SAY("Indian law already protects the smallest farmers. The RBI's Kisan Credit Card "
       "circular says at paragraph 4 that the scheme covers <b>tenant farmers, oral "
       "lessees and share croppers</b> — people who farm land they do not own. So "
       "“you have no land title” is not a lawful reason to refuse them.<br/><br/>"
       "But a Government survey of 58,035 households shows a landless cultivator gets "
       "<b>28%</b> of his credit from banks; a farmer with four to ten hectares gets "
       "<b>80%</b>. The rules are fine. <b>Nobody checks whether individual refusals obey "
       "them.</b><br/><br/>"
       "KisanCert audits one lending decision against the RBI rules <b>in force on the day "
       "it was taken</b>, and issues a signed certificate that a holder of the "
       "issuer's public key can verify."))

a(P("Why this is not a machine-learning problem", "h2"))
a(P("Expect this question early. Three reasons, and the second is the one most people "
    "miss.", "body"))
ex(BUL([
 "<b>Compliance is not a prediction.</b> Given correct facts and a correct reading, the "
 "provision decides the matter. A model that is 95% accurate is simply wrong one time in "
 "twenty, with no way of saying which time.",
 "<b>The law changes on dates.</b> The collateral-free ceiling was Rs 1,60,000 until "
 "1 January 2025 and Rs 2,00,000 after. Identical conduct is lawful one day and a "
 "breach the next. A model trained on past decisions has no representation of that.",
 "<b>An attribution is not a citation.</b> SHAP can say “credit_score contributed "
 "-0.3”. A farmer cannot take that to an Ombudsman. <font face='Courier'>"
 "KCC-MC/4</font> he can."]))
a(Spacer(1, 4))
a(P("So: statistics for prediction, logic for law. That is what <b>neuro-symbolic</b> "
    "means here.", "body"))

a(P("The six layers", "h2"))
ex(TBL([["", "Layer", "Its job"],
        ["L1", "Ground resolution", "What reason is the refusal resting on?"],
        ["L2", "Symbolic engine", "What do the rules in force that day say?"],
        ["L3", "The gate", "Reconcile — but only in the farmer's favour"],
        ["L4", "Certificate", "Sign it and chain it"],
        ["L5", "Verification", "Let a holder of the public key check it"],
        ["L6", "Interfaces", "Caseworker console, and the farmer's page"]],
       [11, 36, 117]))
a(P("The statistical and symbolic halves meet <b>exactly once</b>, at L3, and that "
    "meeting is one-directional.", "body"))

# ------------------------------- PART B -----------------------------------
a(PageBreak())
a(P("Part B · Vocabulary", "h1"))
a(P("You must be able to define each of these without hesitating. A reviewer who hears "
    "you stumble on your own terminology will probe much harder.", "lead"))
ex(TBL([["Term", "Say this"],
 ["Neuro-symbolic", "Two kinds of AI. A statistical model for prediction, a logic rule "
  "base for law. Each does what it is good at."],
 ["Symbolic AI", "Logic and rules — the older branch of AI. Prolog is a symbolic "
  "language."],
 ["Instrument", "One dated RBI circular in my registry. I have fourteen."],
 ["Clause family", "The successive versions of the same rule across circulars."],
 ["Controlling clause", "The specific provision that settles this case."],
 ["Ground", "The reason a refusal rests on."],
 ["The gate", "The component that reconciles the bank's decision with the lawful one."],
 ["Unlawful denial", "A refusal whose ground is impermissible under a rule in force."],
 ["Isomorphism", "Code structured to mirror the legal source, so a reader can check them "
  "line by line."],
 ["TRL 4", "Technology Readiness Level 4 — validated in a laboratory, not yet in "
  "the field."]],
 [38, 126]))
# ------------------------------- PART C -----------------------------------
a(PageBreak())
a(P("Part C · The notebook, cell by cell", "h1"))
a(P("29 code cells. The outputs are already saved, so you can scroll through without "
    "running anything — which is the safer way to present it. Keep the last cell "
    "for live questions.", "lead"))

a(P("§1 Setup — cells 1–2", "h2"))
a(P("Cell 1 prints the project root, the Python version and the SWI-Prolog version.",
    "body"))
ex(SAY("First I check SWI-Prolog is installed, because the rule base genuinely runs in "
       "Prolog — it is not simulated in Python."))
a(P("Cell 2 prints the size of each part of the project.", "body"))
ex(CODE(["Prolog rule base       648 lines",
         "Python (src)         5,442 lines",
         "Evaluation           1,217 lines",
         "Tests                4,180 lines",
         "instruments encoded: 14"]))
ex(SAY("Notice the Prolog is small. That is the point — law is compact when written "
       "as rules. The Python around it is plumbing and tests."))

a(P("§2 The problem — cells 3–4", "h2"))
a(P("Cell 3 prints the survey table; cell 4 draws the bar chart. "
    "<b>Point at the first row and the second-to-last row.</b>", "body"))
ex(SAY("This is the National Sample Survey 77th round — 58,035 rural households, "
       "surveyed by the Government of India. A farmer with under one-hundredth of a "
       "hectare gets <b>28%</b> of his credit from banks and <b>56%</b> from "
       "moneylenders. A farmer with four to ten hectares gets <b>80.5%</b> from banks. "
       "That is a 52-point gap, and it runs in exactly the opposite direction to the "
       "RBI's own rule that banks must lend a defined share to small and marginal "
       "farmers."))
a(P("<b>Why open here:</b> most students open with architecture. Opening with evidence "
    "makes it a real problem rather than a programming exercise.", "body"))

a(P("§3 Dataset processing — cells 5–9", "h2"))
ex(WARN("<b>This is the section your reviewer cares most about.</b> It answers "
        "“did you make these numbers up?” — and it answers it by running, "
        "not by claiming.", GREEN2))
a(P("<b>Cell 5</b> names both source documents with publisher and URL.", "body"))
a(P("<b>Cell 6</b> is the one to linger on:", "body"))
ex(CODE(["nss_report_587_sas_2019.pdf",
         "   recorded 119bbf39626de4a58ec183cf2d327f6a9916116dbe336757...",
         "   on disk  119bbf39626de4a58ec183cf2d327f6a9916116dbe336757...",
         "     60,536,852 bytes   MATCH"]))
ex(SAY("I wrote down the SHA-256 of each PDF. This cell hashes the file on disk and "
       "compares them. If I had edited the PDF, or downloaded a different one, these "
       "would not match. Anyone can repeat this."))
a(P("<b>Cell 7</b> prints the assertions the extractor makes:", "body"))
ex(CODE(["assert rows[-1][1] == 74121          # all-India mean outstanding loan",
         "assert holdings[\"All Sizes\"] == 146454",
         "assert abs(smf - 86.08) < 0.05"]))
ex(SAY("Parsing a table out of a PDF is brittle. If the layout shifts, the parser keeps "
       "running and quietly gives wrong numbers. So each extractor checks itself against "
       "a figure printed in the report. If the parse drifts, the build <b>fails</b> "
       "instead of producing a plausible-looking table."))
a(P("<b>Cell 8</b> lists the nine extracted tables. <b>Cell 9</b> prints one in full, "
    "with its provenance line:", "body"))
ex(CODE(["# NSS Report 587, Statement 5.8 (NSS 77th round, 2019).",
         "<0.01    28.0   71.8   5.7   26883"]))
ex(SAY("Every CSV opens with the exact statement number it came from. So the 28% you saw "
       "a moment ago traces all the way back: notebook, to CSV, to Statement 5.8, to the "
       "published government report."))

a(P("§4 Calibration — cells 10–12", "h2"))
a(P("Cell 10 generates 5,000 applications. Cell 11 compares them against the survey. "
    "<b>Say both halves of this, or it sounds like a dodge.</b>", "body"))
ex(SAY("The <b>population</b> is real — every characteristic sampled from NSS "
       "marginals. The <b>bank's decision layer is modelled</b>, because no public "
       "dataset anywhere records an individual Indian farm-credit refusal with its "
       "reason. That layer has exactly one free parameter, and it is fitted to reproduce "
       "the measured institutional-access share, not chosen by hand."))
ex(CODE(["largest access deviation (n >= 50) : 0.94 points",
         "largest access deviation, all classes : 4.33 points"]))
a(P("<b>If asked why there are two numbers:</b>", "h3"))
ex(SAY("Two size classes hold only 22 and 34 rows out of 5,000, because that is how rare "
       "those holdings are in reality. A proportion estimated from 22 rows is noise. So "
       "the headline uses classes with at least 50 rows — and I print the "
       "all-classes figure underneath so nothing is hidden."))
a(P("<b>Cell 12</b> is the independent check, and the one that could genuinely have "
    "failed:", "body"))
ex(SAY("Institutional access was <i>fitted</i>, so agreeing with it only proves the "
       "fitting worked. The small-and-marginal share was <b>not</b> fitted — and the "
       "Agriculture Census is a different survey entirely, 146 million holdings. "
       "87.95% against 86.07%."))
a(P("§5 The rule base — cells 13–15", "h2"))
ex(WARN("<b>This is your contribution.</b> Everything else is machinery. Slow down here.",
        GREEN2))
a(P("<b>First, teach Prolog in thirty seconds</b> — your guide may not know it.",
    "h3"))
ex(SAY("Prolog is a logic language. You state facts and rules, then ask questions. You "
       "never write loops."))
a(P("<b>Cell 13</b> shows the eligibility rule, read out of the file rather than "
    "retyped:", "body"))
ex(CODE(["eligible_category(tenant_farmer).",
         "eligible_category(share_cropper).",
         "",
         "kcc_eligible(F) :-",
         "    occupation(F, farmer),",
         "    farmer_category(F, C),",
         "    eligible_category(C)."]))
ex(SAY("<font face='Courier'>:-</font> means <b>if</b>. Commas mean <b>and</b>. Read it "
       "aloud: F is KCC-eligible <b>if</b> F's occupation is farmer, <b>and</b> F's "
       "category is C, <b>and</b> C is an eligible category.<br/><br/>"
       "Now look at the categories — tenant_farmer, share_cropper. Those are the "
       "words in paragraph 4 of the circular. <b>A reader can hold the circular beside "
       "the code and check them line by line.</b> That is called isomorphism, and it is "
       "the whole method."))
a(P("<b>Cell 14</b> shows the registry — the distinctive part:", "body"))
ex(CODE(["instrument('COLL-19', '...RBI/2018-19/118...',",
         "           '2019-02-07', '2019-02-07', '2025-01-01', binding, verified).",
         "instrument('COLL-24', '...RBI/2024-2025/96...',",
         "           '2024-12-06', '2025-01-01', open, binding, verified).",
         "",
         "collateral_free_ceiling(D, 200000) :- in_force('COLL-24', D), !.",
         "collateral_free_ceiling(D, 160000) :- in_force('COLL-19', D), !."]))
ex(SAY("Each circular carries <b>its own validity window</b>. COLL-19 ran until January "
       "2025; COLL-24 took over. So the ceiling is not a constant — it is looked up "
       "by date."))
a(P("The <font face='Courier'>!</font> is a <b>cut</b> — “stop searching, this "
    "is the answer”. Without it Prolog would keep going and could return an older "
    "ceiling as a second solution.", "body"))
a(P("<b>Cell 15</b> queries the registry at three dates:", "body"))
ex(CODE(["on 2018-01-01:   4 instruments in force",
         "on 2024-06-01:   7 instruments in force",
         "on 2026-09-01:   8 instruments in force"]))
ex(SAY("In 2018 only four were live, and kcc_eligibility is not among the governing "
       "families — <b>the registry's KCC instrument is the Master Circular of July "
       "2018.</b> The system says so rather than applying a rule it cannot date. "
       "(A 2017 Master Circular had the same paragraph 4; it is not encoded.)"))

a(P("§6 The payoff — cell 16", "h2"))
ex(WARN("<b>The most distinctive result in the project.</b> Do not rush it.", GREEN2))
ex(CODE(["2018-01-01   DENY               PSL-16/farm-credit   protected=False",
         "2018-09-01   MANDATORY_REVIEW   KCC-MC/4             protected=True",
         "2024-06-01   MANDATORY_REVIEW   KCC-MC/4             protected=True",
         "2026-09-01   MANDATORY_REVIEW   KCC-MC/4             protected=True"]))
ex(SAY("Same farmer. Same land. Same loan. Same reason recorded by the bank. <b>The only "
       "thing I changed is the day it is judged on.</b><br/><br/>"
       "In January 2018 the registry holds no KCC rule, so no breach is found and the "
       "refusal stands in the registry's terms — and notice it binds to the "
       "priority-sector rule that <i>is</i> in the registry, rather than borrowing one it "
       "cannot date. From September 2018 the Master Circular is in the registry and the "
       "refusal is stopped. This shows the dated registry at work, not a change in the "
       "law: the 2017 circular had the same paragraph 4.<br/><br/>"
       "A decision is judged against the registry's law for <b>the day it was taken</b>. "
       "Most rule engines only ever encode today's rule."))

a(P("§7 The risk model — cells 17–18", "h2"))
ex(SAY("This is the ‘neuro’ half — XGBoost over twelve features. But say "
       "this clearly: <b>this model is the thing being audited, not my contribution.</b> "
       "It stands in for the credit engine a bank already runs. It is never allowed to "
       "decide a question of law."))
a(P("<b>The two AUC figures, and why you report both:</b>", "h3"))
ex(TBL([["Figure", "What it is", "What it means"],
        ["0.82 (one split), about 0.78 over 100", "UCI German Credit — 1,000 real "
         "files from a 1970s German bank, with observed repayment outcomes",
         "The only model number measured against real outcomes, and 0.82 is a "
         "favourable draw. It says nothing about Indian farm lending."],
        ["0.65", "In-domain, against a label this project generated",
         "Says nothing about reality. Reported anyway, rather than quietly dropped."]],
       [18, 68, 78]))

a(P("§8 The classifier — cells 19–20", "h2"))
ex(WARN("<b>This is your answer to “where is the machine learning?”</b> Do both "
        "halves — the half that works, and the half that does not.", GREEN2))
ex(CODE(["no_land_title                     -> landholding   via recorded_reason_code",
         "\"Applicant could not furnish...\"   -> landholding   via classified_from_text",
         "\"CIBIL below cut-off\"              -> credit_score  via classified_from_text",
         "\"patta not available\"              -> ABSTAINS      (ranked 0.987)"]))
ex(SAY("A real bank does not write <font face='Courier'>no_land_title</font> in a box. It "
       "writes a sentence. My exact-string map has sixteen codes, and anything else used "
       "to fall straight through — <b>no rule tested it, and the farmer silently "
       "lost the protection.</b> A classifier now reads a ground out of the free text. It "
       "sits <b>after</b> the exact-code lookup, so a recorded code always wins."))
a(P("<b>Then the honest half — this is what makes it good:</b>", "h3"))
ex(SAY("Look at <font face='Courier'>patta not available</font>. <i>Patta</i> is the "
       "Tamil Nadu land record — exactly what this should catch. The model ranks it "
       "landholding <b>correctly</b>, at 0.987. My floor is 0.99. So it stays "
       "silent.<br/><br/>"
       "That floor is not arbitrary. I harvested 35 real refusal phrasings from State "
       "Level Bankers' Committee agendas and RBI reports, each machine-checked to appear "
       "verbatim in the page I fetched. Adding them forced the floor from 0.93 up to "
       "0.99. At 0.99 it ranks the right ground 31 times out of 35 — and acts on "
       "<b>one case in seventeen</b>.<br/><br/>"
       "<b>It is safe and nearly silent. I did not lower the floor to make that number "
       "look better.</b>"))

a(P("§9 The gate — cells 21–22", "h2"))
a(P("<b>Cell 21</b> prints the actual function. It is about twenty lines.", "body"))
ex(CODE(["if bank_decision == \"deny\" and unlawful_denial:",
         "    return GateOutcome(final_decision=lawful_decision, gated=True, ...)",
         "",
         "return GateOutcome(final_decision=bank_decision, gated=False, ...)"]))
ex(SAY("One branch can change the outcome, and only when the bank <b>denied</b>. "
       "Everything else stands as the lender decided. <b>There is no code path from "
       "approve to deny.</b> Not a threshold, not a setting — a design invariant of "
       "the control flow that you can read in ten seconds."))
a(P("<b>Cell 22</b> checks it over every case the cell enumerates:", "body"))
ex(CODE(["approve  True   -> approve",
         "approve  False  -> approve",
         "deny     True   -> mandatory_review",
         "deny     False  -> deny",
         "approvals turned into refusals: 0"]))
ex(SAY("Zero. And over the full corpus: approvals never turned into refusals, "
       "<b>665 of 665</b> — a regression count that checks the invariant, not the "
       "argument for it. Why it matters — a compliance auditor that could turn an "
       "approval into a refusal would be unsafe at any accuracy."))
a(P("§10 The certificate — cells 23–24", "h2"))
ex(CODE(["untouched certificate     integrity : intact",
         "one word changed          integrity : altered",
         "                          reason    : hash mismatch",
         "public key: d6ae70...  (32 bytes)"]))
ex(SAY("Two mechanisms. A <b>hash chain</b> — each record's fingerprint includes the "
       "previous one's, so you cannot quietly rewrite history. An <b>Ed25519 "
       "signature</b> — proves who issued it.<br/><br/>"
       "I change one word, and it reports altered. And verifying needed the certificate "
       "and the issuer's <b>32-byte</b> public key — not the bank's model, not its "
       "database. The verifier never takes that key from the certificate, because a "
       "forger would print their own. That is what lets an officer at an Ombudsman's "
       "desk check it."))
ex(WARN("<b>Say this before you are asked:</b> the certificate does <i>not</i> prove the "
        "facts the bank entered were true. It proves the record has not changed since it "
        "was issued. The certificate says so on its face."))

a(P("§11 Evaluation — cells 25–26", "h2"))
ex(TBL([["", "Track", "Result", "Weight as evidence"],
 ["A", "22 golden cases written by hand from instrument text", "22 / 22",
  "<b>Strongest</b> — can genuinely fail"],
 ["B", "Prolog engine vs an independent Python mirror", "100% on nine measures",
  "<b>Consistency only</b>, not validation"],
 ["C", "100 mutations across six certificate fields, by someone without the key",
  "100 / 100", "By construction"],
 ["D", "Governing clause at every registry date boundary", "53/53 and 13/13", "Strong"],
 ["E", "Corpus marginals vs NSS 77 and AgCensus", "0.94 points", "External check"],
 ["F", "Re-run after the registry gains later law", "5 / 5 byte-identical", "Strong"]],
 [9, 62, 38, 55]))
ex(SAY("Six tracks. The important thing is knowing <b>which one is weak</b>. Track B "
       "shows 100%, but that is my Prolog engine agreeing with a Python mirror — "
       "<b>both implement my same reading of the same circulars.</b> Two implementations "
       "agreeing proves they agree; it does not prove the reading is right. It did catch "
       "a real bug.<br/><br/>"
       "<b>Track A is the real test</b> — 22 cases where I wrote the expected "
       "outcome from the circular text <i>before</i> running the engine. That is where it "
       "can actually be shown wrong."))
ex(WARN("<b>Saying this yourself, before anyone asks, is the single most credible thing "
        "you can do in the whole review.</b>", GREEN2))

a(P("§12 What it gets wrong — cells 27–28", "h2"))
ex(WARN("<b>Your strongest beat.</b> Every project shows what worked. Showing that you "
        "attacked your own system, found something that defeated its purpose, and fixed "
        "it — that is what separates engineering from a demo.", GREEN2))
a(P("<b>Cell 27 — defect 16:</b>", "h3"))
ex(CODE(["2026-09-01   -> mandatory_review",
         "01/09/2026   -> REFUSED: must be an ISO calendar date",
         "2026-02-30   -> REFUSED",
         "garbage      -> REFUSED"]))
ex(SAY("Dates are compared as text, which is correct for ISO format. But "
       "<font face='Courier'>01/09/2026</font> — the ordinary Indian way of writing "
       "a date — <b>sorted before every rule in my registry</b>. No law in force, no "
       "protection, and a tenant farmer refused for having no land title was left "
       "refused.<br/><br/>"
       "<b>It raised no error. It silently gave the wrong answer — on the exact case "
       "the system exists to catch.</b><br/><br/>"
       "It now refuses anything that is not an ISO date. Twenty-six tests cover it. That "
       "is one of nineteen defects I found, and four shared that shape: a silent fallback "
       "where there should have been a refusal."))
a(P("<b>Cell 28 — the gap you deliberately left unfixed:</b>", "h3"))
ex(CODE(["grounds no reason code reaches: ['kcc_registered']",
         "psl_entitled    True",
         "outcome         deny   <- he is left refused"]))
ex(SAY("I found this reading my own code. <font face='Courier'>kcc_registered</font> is "
       "accepted as a ground but no rule tests it, so a priority-sector-entitled farmer "
       "refused purely for not holding a KCC is left refused. <b>I did not write a rule, "
       "because no circular I have settles whether that is lawful.</b> Inventing one is "
       "exactly the error defects 18 and 19 were about. It is documented and pinned by a "
       "test."))

a(P("§13 Playground — cell 29", "h2"))
a(P("<b>Leave this cell open at the end.</b> When someone asks “what if the farmer "
    "were…?”, change a field and re-run. It answers in ten seconds.", "body"))
ex(TBL([["Change", "What you should see"],
 ["ON_DATE = \"2018-01-01\"", "the refusal <b>stands</b> — the registry holds no KCC "
  "rule before July 2018"],
 ["BANK_DECISION = \"approve\"", "the approval survives; breaches are still listed"],
 ["REASON = \"patta not available\"", "abstains — correct reading, below the floor"],
 ["collateral_demanded = 0, rate_charged = 7.0", "the two extra breaches disappear"],
 ["ON_DATE = \"01/09/2026\"", "<b>raises</b> rather than guessing"]],
 [62, 102]))
# ------------------------------- PART D -----------------------------------
a(PageBreak())
a(P("Part D · The website demo", "h1"))
ex(WARN("<b>Show the website BEFORE the notebook.</b> They see it work while they are "
        "fresh; then the notebook explains how. The other way round, they are saturated "
        "before they see anything run.", GREEN2))
ex(TBL([["", "Click", "Say"],
 ["1", "Preset <b>Tenant farmer + collateral</b> -&gt; Audit decision",
  "A tenant farmer in Bihar, no land in his own name, asks for Rs 1,20,000. The bank "
  "refuses, recording <font face='Courier'>no_land_title</font>. The refusal is stopped "
  "before issuance under KCC-MC/4 — and it found two more breaches: collateral "
  "demanded below the Rs 2,00,000 ceiling, and 9.5% charged against the 7% rate."],
 ["2", "Preset <b>Refusal in the bank's own words</b> -&gt; Audit",
  "Free text, no matching code. It reports classified_from_text and the same clause "
  "fires. Now type <font face='Courier'>patta not available</font> and audit again "
  "— it abstains, because it is below the confidence floor."],
 ["3", "Preset <b>Before the registry's KCC rules (2018)</b> -&gt; Compare -&gt; 2026-09-01",
  "Same facts, different outcome because the registry's content differs. Deny in 2018, "
  "mandatory review in 2026."],
 ["4", "<b>Registry</b> tab -&gt; 2018",
  "Four of fourteen instruments in force, and no KCC eligibility rule at all. That is "
  "why the answer differed."],
 ["5", "Tab 2, <b>reload</b>, switch to Tamil",
  "The farmer's copy, in his own language, on a phone. The citation stays in English "
  "— a translated circular number is useless to the officer who must look it up."],
 ["6", "<b>Verify</b>, then <b>Tamper test</b>",
  "Verified, intact. Now I flip one field — altered."]],
 [8, 46, 110]))

# ------------------------------- PART E -----------------------------------
a(PageBreak())
a(P("Part E · Questions you will be asked", "h1"))
a(P("Read these aloud twice tonight. The wording matters — each one concedes "
    "something before it claims something, which is what makes it believable.", "lead"))

for q, ans in [
 ("Why is the accuracy exactly 100%?",
  "Compliance is not a prediction. Given correct facts and a correct reading, the "
  "provision decides the matter. The 100% is two implementations of the same reading "
  "agreeing — a consistency check, not validation. It did catch a real defect. But "
  "the 22 golden cases, written by hand from the circular text, are where the engine can "
  "actually fail."),
 ("Is the dataset real or synthetic?",
  "The population is real — 58,035 households, every characteristic traced to a "
  "named table in a named government report. The bank's decision layer is modelled, "
  "because no such data is public anywhere, and its one free parameter is fitted to a "
  "real measured quantity. Part E reports how close it lands: within 0.94 percentage "
  "points."),
 ("Where is the ‘neuro’ in neuro-symbolic?",
  "Two places, doing different jobs. The risk model is the thing being audited, not the "
  "contribution — it stands in for the bank's existing engine, and on real German "
  "repayment data it scores AUC about 0.78 over 100 random splits (0.82 on one). "
  "The classifier is the other one, and it feeds the symbolic "
  "layer rather than replacing it. The symbolic side is always authoritative."),
 ("Is the machine learning any good?",
  "On real text it ranks the correct ground 31 times out of 35. But at the confidence "
  "floor that keeps it safe, it acts on only one case in seventeen. It is safe and nearly "
  "silent, and the committed evaluation says exactly that. It closes a real gap and is "
  "not yet useful enough to rely on."),
 ("What is the biggest weakness?",
  "A lender can defeat the gate by recording a different reason code. The system checks "
  "what the bank <i>says</i>, not what it <i>did</i>. There is a partial mitigation "
  "— the certificate reports when the recorded ground is contradicted by the "
  "applicant's own file — but it is a mitigation and I describe it as one."),
 ("Why Prolog and not just Python?",
  "Because a statute is already a list of conditions, and Prolog is written as "
  "conditions. A reader can hold the circular beside the rule and check them line by "
  "line. That property is what let me find two defects by re-reading the circulars "
  "rather than by testing."),
 ("What would you do next?",
  "Get a second person to write expected outcomes from the circular text independently. "
  "Right now one person read the law and that same person wrote the code. After that, "
  "real bank decision records — which is a data-access problem, not a programming "
  "one."),
 ("How do I know the rules match the real circulars?",
  "Every encoded provision was checked word by word against the downloaded circular. "
  "Twenty-three of twenty-five matched exactly. The two that did not were real defects in "
  "my code, and both are documented. The check itself is in docs/RULE_PROVENANCE.md."),
]:
    a(P(q, "h3"))
    ex(SAY(ans))

# ------------------------------- PART F -----------------------------------
a(PageBreak())
a(P("Part F · Tonight, and tomorrow morning", "h1"))
a(P("Tonight", "h2"))
ex(NUM(["Read <b>Part A</b> until you can say it without looking at the page.",
        "Open the notebook and scroll all 29 cells. <b>Do not run them</b> — the "
        "outputs are already saved.",
        "Read <b>Part E</b> out loud, twice.",
        "Sleep. Do not change anything in the project."]))

a(P("One hour before the review", "h2"))
ex(CODE(["cd \"/Users/hariharansundaramoorthy/Documents/my projects/kisancert\"",
         "./demo.sh check"]))
a(P("Expect <b>717 passed</b> (about 80 seconds), <b>14 measures at 100%</b>, "
    "<b>6 of 8 real cases</b>. "
    "Then start the server and leave it running — it takes about fifteen seconds to "
    "load and you do not want that pause in the room:", "body"))
ex(CODE(["./demo.sh serve"]))
ex(BUL(["Open two browser tabs: <font face='Courier'>http://127.0.0.1:8077/</font> and "
        "<font face='Courier'>http://127.0.0.1:8077/certificate/1</font>",
        "Open the notebook and <b>run its first cell once</b>, so Prolog is warm",
        "Have one terminal open in the project folder"]))
ex(WARN("Tab 2 will say <b>“No certificate numbered 1”</b> until you run the "
        "first audit. That is correct — the ledger starts empty and beat 1 creates "
        "certificate #1. Reload it when you get there. Do not be thrown by it."))

a(P("The order to present in", "h2"))
ex(TBL([["", "What", "Minutes", "Why"],
 ["1", "<font face='Courier'>./demo.sh data</font> — the 52-point gap", "2",
  "The problem, in evidence, before any code"],
 ["2", "<b>Website</b>, the six clicks in Part D", "6",
  "They see it work while they are fresh"],
 ["3", "<b>Notebook</b> — sections 3, 5, 9, 12", "6",
  "Now explain how, with their interest already earned"],
 ["4", "<b>Notebook section 13</b>, live", "—",
  "Leave it open for “what if…?” questions"]],
 [8, 62, 16, 78]))
ex(WARN("<b>If you only get five minutes:</b> the NSS gap, the website flagship case, "
        "and defect 16. The problem, the system working, and the bug you found in your "
        "own code."))

a(P("The three things that will carry you", "h2"))
ex(NUM(["<b>The 52-point gap</b> — explains why the project exists.",
        "<b>The one-directional gate</b> — explains why it is safe to deploy.",
        "<b>Defect 16</b> — explains why you should be believed, because you "
        "attacked your own system, found something that defeated its purpose, and said "
        "so."]))
a(Spacer(1, 6))
ex(SAY("The rules already protect these farmers. The gap was that nobody checked. Now "
       "something does — and it leaves a signed record a third party can check."))

build(s)
print("wrote", OUT)
