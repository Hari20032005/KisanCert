# -*- coding: utf-8 -*-
"""Rebuild the final report to the MTECH_SE template chapter structure.

Reads the humanised report, applies the template's eight chapters, inserts the
missing Description/Goals and Cost Analysis, and writes a new DOCX.
"""
import copy, re, sys
import docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

SRC = "docs/SWE3004_Final_Report_KisanCert_22MIS0340_Humanized.docx"
OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/_stage1.docx"

d = docx.Document(SRC)
body = d.element.body


def P(text, **kw):
    for p in d.paragraphs:
        if p.text.strip() == text:
            return p
    raise KeyError(text)


def set_text(p, text):
    if not p.runs:
        p.add_run(text)
    else:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r.text = ""


def max_bm():
    ids = [int(b.get(qn("w:id"))) for b in body.iter(qn("w:bookmarkStart"))
           if (b.get(qn("w:id")) or "").isdigit()]
    return max(ids) if ids else 0


_BM = [max_bm()]


def bookmark(p, name):
    _BM[0] += 1
    s = OxmlElement("w:bookmarkStart"); s.set(qn("w:id"), str(_BM[0])); s.set(qn("w:name"), name)
    e = OxmlElement("w:bookmarkEnd"); e.set(qn("w:id"), str(_BM[0]))
    p._p.insert(0, s); p._p.append(e)


def clone_after(anchor, text, indent=None, bookmark_name=None):
    new = copy.deepcopy(anchor._p)
    anchor._p.addnext(new)
    p = Paragraph(new, anchor._parent)
    set_text(p, text)
    for r in p.runs[1:]:
        r.text = ""
    if indent is not None:
        p.paragraph_format.first_line_indent = indent
    if bookmark_name:
        for b in p._p.iter(qn("w:bookmarkStart")):
            b.getparent().remove(b)
        for b in p._p.iter(qn("w:bookmarkEnd")):
            b.getparent().remove(b)
        bookmark(p, bookmark_name)
    return p


def add_after(anchor, text, template, indent=None, bold_lead=None, bookmark_name=None):
    new = copy.deepcopy(template._p)
    anchor._p.addnext(new)
    p = Paragraph(new, anchor._parent)
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    if bold_lead:
        r = p.add_run("\u25aa\u2003"); r.bold = False
        r = p.add_run(bold_lead); r.bold = True
        r = p.add_run(text); r.bold = False
    else:
        p.add_run(text)
    if indent is not None:
        p.paragraph_format.first_line_indent = indent
    if bookmark_name:
        bookmark(p, bookmark_name)
    return p


def elements(start_p, end_p):
    kids = list(body.iterchildren())
    i, j = kids.index(start_p._p), kids.index(end_p._p)
    return kids[i:j]


def detach(els):
    for e in els:
        body.remove(e)


# ---------------------------------------------------------------- chapter 2
ch2_title = P("LITERATURE REVIEW")
set_text(ch2_title, "DISSERTATION / INTERNSHIP DESCRIPTION AND GOALS")

h21 = P("2.1  Law as Executable Logic")
old2 = [q for q in d.paragraphs if re.match(r"^2\.(\d+)\s", q.text)]
template_h = h21
template_body = P("The foundational demonstration that statute can be executed, and not merely "
                  "described, is Sergot et al. (1986), who rendered the British Nationality "
                  "Act 1981 as a Prolog program. That work established the feasibility of the "
                  "approach and its characteristic difficulties. Open texture, counterfactual "
                  "provisions, and the need to keep the formalisation separable from the "
                  "interpretation so that a lawyer can audit the second without reading the "
                  "first. The discipline it introduced, that the encoded rule stands in visible "
                  "correspondence with the sentence it encodes, is the discipline this project "
                  "adopted. Section 3.2 describes how.")

cursor = ch2_title
new = clone_after(cursor, "2.1  Project Description", indent=None, bookmark_name="tocs2xnew1"); cursor = new
intro = [
 "KisanCert is a compliance auditor for agricultural credit. It accepts an application, the "
 "lender's decision, the ground recorded for a refusal and the date of that decision, and "
 "returns the lawful decision, the provision that settles it, and a signed certificate that a "
 "third party can verify without access to the lender's model or data. It does not score "
 "creditworthiness and does not decide who deserves a loan. It asks a narrower and more "
 "answerable question: is the reason the lender recorded one that the law allowed on the day "
 "the decision was taken?",
 "The system is built in six layers. A neural layer reads the ground from the lender's recorded "
 "code or free text, and abstains when it is not confident. A symbolic layer resolves the "
 "instrument in force on the decision date and derives the entitlement. A one-directional gate "
 "reconciles the lender's decision with that entitlement, and can stop an unlawful refusal but "
 "can never turn an approval into a refusal. A certificate ledger records the result in a hash "
 "chain and signs it. A verifier re-walks the chain offline. Two interfaces present the result "
 "to a caseworker and to the farmer.",
 "The work is deliberately narrow. It covers the retail agricultural credit that the Kisan "
 "Credit Card scheme and the priority-sector directions govern, and it treats a refusal as the "
 "unit of analysis. It does not model the lender's internal credit policy, and it does not "
 "replace a court, an ombudsman or a credit committee. Its claim is that the legal question can "
 "be decided mechanically, consistently and auditable, and that the record of that decision can "
 "be made tamper-evident.",
]
for i, text in enumerate(intro):
    new = add_after(cursor, text, template_body, indent=None if i == 0 else 457200); cursor = new

new = clone_after(cursor, "2.2  Goals and Objectives", indent=None, bookmark_name="tocs2xnew2"); cursor = new
new = add_after(cursor, "The project set out to answer one question and six subordinate ones. The "
              "subordinate objectives are stated as outcomes that can fail, not as activities.",
              template_body, indent=None); cursor = new
goals = [
 ("Bind the decision to the law in force. ", "Every assessment must select the instrument that governed on the decision date, not the instrument in force when the software was written."),
 ("Make the gate one-directional. ", "No code path may convert an approval into a refusal; the gate may only block an unlawful refusal and escalate it."),
 ("Make the record tamper-evident. ", "Each assessment must be hash-chained and signed, and alteration must be detectable at the first broken link."),
 ("Make verification independent. ", "A certificate must be verifiable offline with the issuer's public key and no access to the lender, the model or the data."),
 ("Calibrate to a real population. ", "The evaluation population must be tied to published NSS and Agriculture Census distributions, not invented."),
 ("Prefer abstention to a guess. ", "The free-text classifier must decline when its confidence is low, and the certificate must say whether the ground was recorded or inferred."),
 ("Serve both readers. ", "A caseworker and a farmer must each be able to understand the outcome, in the farmer's language, without reading the code."),
]
for lead, text in goals:
    new = add_after(cursor, text, template_body, indent=457200, bold_lead=lead); cursor = new

new = clone_after(cursor, "2.3  Scope and Deliverables", indent=None, bookmark_name="tocs2xnew3"); cursor = new
new = add_after(cursor, "The scope is fixed by what the evidence can support. In scope are retail "
              "agricultural credit decisions governed by the Kisan Credit Card scheme and the "
              "priority-sector directions, refusals that carry a recorded reason code or free "
              "text, and decision dates between 2010 and 2027. Out of scope are loan pricing, "
              "underwriting, the lender's commercial judgement, adjudication of disputed facts, "
              "production integration with a core banking system, and any use of real borrower "
              "records. The system is a compliance layer beside a lender, not a replacement for "
              "one.", template_body, indent=None); cursor = new
new = add_after(cursor, "The deliverables are a running system, a rule base of fourteen dated "
              "instruments across seven clause families, a signed certificate format with an "
              "offline verifier, a caseworker console and a farmer certificate page in five "
              "languages, 717 automated tests, 22 hand-written golden cases, eight reconstructed "
              "real incidents, and the evaluation reported in Chapter 7.",
              template_body, indent=457200); cursor = new
new = clone_after(cursor, "2.4  Review of the Literature", indent=None, bookmark_name="tocs2xnew4"); cursor = new
new = add_after(cursor, "The review that follows is organised in four strands. Each supplies a "
              "component the design needed, and each stops short at the point where this work "
              "begins.", template_body, indent=None); cursor = new

# renumber the old 2.1-2.10 to 2.4-2.13 (text only; bookmarks stay)
for q in old2:
    m = re.match(r"^2\.(\d+)(\s+.*)$", q.text)
    n = int(m.group(1))
    set_text(q, f"2.{n+4}" + m.group(2))

# ---------------------------------------------------------------- chapter 3/4 split
h31 = P("3.1  Design Approach")
set_text(h31, "3.1  System Architecture")
h32 = P("3.2  Materials and Methods")
h35 = P("3.5  Software Requirements")
keep3 = [q for q in d.paragraphs if re.match(r"^3\.[5-9]\s", q.text)]
ch3_title = P("DESIGN APPROACH AND DETAILS")
set_text(ch3_title, "TECHNICAL SPECIFICATION")
ch4 = P("CHAPTER 4")
ch5 = P("CHAPTER 5")
ch6 = P("CHAPTER 6")
ch4_title = P("SCHEDULE, TASKS AND MILESTONES")

A = elements(h32, h35)          # old 3.2 - 3.4
B = elements(ch5, ch6)          # old chapter 5
C = elements(ch4, ch5)          # old chapter 4
detach(A); detach(B); detach(C)

# chapter 3 keeps 3.1 and 3.5-3.9; renumber the kept sections down by three
for q in keep3:
    m = re.match(r"^3\.(\d+)(\s+.*)$", q.text)
    n = int(m.group(1))
    set_text(q, f"3.{n-3}" + m.group(2))

# renumber A: 3.2->4.2, 3.3->4.3, 3.4->4.4 (including sub-subsections)
for e in A:
    if e.tag != qn("w:p"):
        continue
    q = Paragraph(e, body)
    m = re.match(r"^3\.(2|3|4)((?:\.\d+)?)(\s+.*)$", q.text)
    if m:
        set_text(q, f"4.{m.group(1)}{m.group(2)}" + m.group(3))

# chapter 5 head/title from the old chapter 5 block, now chapter 4
b_head, b_title = Paragraph(B[0], body), Paragraph(B[1], body)
set_text(b_head, "CHAPTER 4")
set_text(b_title, "DESIGN APPROACH AND DETAILS")
B_body = B[2:]

# chapter 4 (old schedule block) becomes chapter 5
set_text(Paragraph(C[0], body), "CHAPTER 5")

# renumber B sections 5.x -> 4.(x+4)
for e in B_body:
    if e.tag != qn("w:p"):
        continue
    q = Paragraph(e, body)
    m = re.match(r"^5\.(\d+)(\s+.*)$", q.text)
    if m:
        set_text(q, f"4.{int(m.group(1))+4}" + m.group(2))
# renumber C sections 4.x -> 5.x
for e in C:
    if e.tag != qn("w:p"):
        continue
    q = Paragraph(e, body)
    m = re.match(r"^4\.(\d+)(\s+.*)$", q.text)
    if m:
        set_text(q, f"5.{m.group(1)}" + m.group(2))

# ---------------------------------------------------------------- insert new chapter 4
# cursor is the last element before CHAPTER 6 after the detach; insert in order
cursor_p = Paragraph(ch6._p.getprevious(), body) if ch6._p.getprevious() is not None else None

def insert_before_ch6(els):
    for e in els:
        ch6._p.addprevious(e)

insert_before_ch6([B[0], B[1]])
# new 4.1 Design Approach
h41 = copy.deepcopy(h31._p)
for b in list(h41.iter(qn("w:bookmarkStart"))): b.getparent().remove(b)
for b in list(h41.iter(qn("w:bookmarkEnd"))): b.getparent().remove(b)
ch6._p.addprevious(h41)
h41p = Paragraph(h41, body); set_text(h41p, "4.1  Design Approach"); bookmark(h41p, "tocs4xnew1")
paras41 = [
 "The design is organised around a single structural commitment: the symbolic layer is "
 "authoritative on every question of law, and the learned layer is allowed only to propose the "
 "ground on which the legal question is asked. That division is what makes the output "
 "auditable. A reviewer can check a rule against the sentence it encodes; a reviewer cannot "
 "check a weight against a statute.",
 "The second commitment is the direction of the gate. The gate reconciles the lender's decision "
 "with the lawful outcome, and it may move a refusal to a mandatory human review. It has no "
 "path from an approval to a refusal. This is not a tuning choice but a property of the code: "
 "the reconciliation function is total in one direction and undefined in the other, and the "
 "test suite asserts that no approval is ever worsened.",
 "The third commitment is that the certificate, not the console, is the unit of accountability. "
 "Every assessment produces a canonical payload, a chain hash and a signature. The interfaces "
 "are views over that record, and the record survives the interface. This is what allows a "
 "farmer, a caseworker, an auditor and a court to read the same facts.",
]
tpl = template_body
for i, text in enumerate(paras41):
    el = copy.deepcopy(tpl._p); ch6._p.addprevious(el)
    p = Paragraph(el, body)
    for r in list(p.runs): r._element.getparent().remove(r._element)
    p.add_run(text)
    p.paragraph_format.first_line_indent = None if i == 0 else 457200
insert_before_ch6(A)
insert_before_ch6(B_body)
insert_before_ch6(C)

# ---------------------------------------------------------------- chapter titles 6/7
set_text(P("PROJECT DEMONSTRATION"), "DISSERTATION / INTERNSHIP DEMONSTRATION")
set_text(P("RESULT AND DISCUSSION"), "COST ANALYSIS / RESULT AND DISCUSSION")

d.save(OUT)
print("wrote", OUT)
