# Final report: verification against the template and the current project

Checked on 14 October 2026. **Report:** `docs/SWE3004_Final_Report_KisanCert_22MIS0340.docx` (built 18:01; its PDF is 86 pages).
**Template:** `~/Downloads/MTECH_SE Final Project Report.docx`. **Project state:** `main` at `1a669ba` (717 passed, 1 skipped; 718 collected).

## Status: fixed

Every item below was fixed in the report builders (`docs/report_*.py`) and the report rebuilt. The findings that follow are kept
as they were found; this block says what became of each.

| Finding | Result |
|---|---|
| F1, F2 Contents and lists without correct page numbers | Contents is now generated from the headings (all 87 chapter and section entries, plus the front matter, References and Appendix A); List of Figures and List of Tables carry real page numbers. 95 Contents rows, 11 figures and 34 tables were checked against the PDF's own text: all match |
| F3 Appendix printed page numbers | The appendix is its own section with an empty footer; it prints no number |
| F4 Executive Summary 259 words | 197 words |
| F5 Acknowledgement | Names the Head, both MTech SE coordinators and the SCORE coordinator |
| F6 No equations | Seven numbered Word equations (Eqn. 3.1-3.3, 5.1-5.4), each cited; the Symbols list now holds only symbols the text uses |
| F7 Two references never cited | Chen and Guestrin (2016) and Hofmann (1994) are cited where XGBoost and German Credit are introduced |
| Section B: counts, defect F, limitations, overclaims | 718 collected / 717 passing, 25 defects (A to F), 11,487 lines, eight limitations, ten endpoints, RBI Ombudsman, public-key wording; see the diff of `docs/report_*.py` |
| Chapter 1 to References length | 72 pages (the template asks for 70) |

Found and fixed while doing this, not in the list below: code listings shared the table counter, so the text said "Table 5.1" over a
caption reading "Table 5.5" (listings now number apart); Chapter 2's sections ran 2.6, 2.8, 2.9, 2.10, 2.7; eight paragraphs the
template wants indented were flush; the endpoint table said `GET /api/verify` for what is a POST and
omitted the QR endpoint; "undergraduate project" in the acknowledgement of an MTech report; the file's author read "python-docx".

How the numbers are produced: `python3 docs/paginate_report.py` builds, renders with LibreOffice, reads where each bookmark landed
and builds again until the numbers settle; it writes the `.docx`, the `.pdf` and `docs/report_pages.json`. Body entries are Word
fields (select all and press F9 in Word if its pagination differs from LibreOffice's); the six roman-numbered front-matter entries
are plain text. Edit the report in the builders, not in Word, or the next rebuild undoes the Word edits.

## Verdict

The report is **well built and close**: the layout rules that cost the most effort all pass, and it already carries most of this
session's changes. It is **not yet correct** in three ways: (1) the page-number machinery (Contents, List of Figures, List of Tables,
Appendix numbering) is unfinished, (2) the newest work (the hostile-input defect and three honest limitations) is missing and the
test and defect counts are stale, and (3) six smaller template rules are not met. Everything below was checked in code, not by eye,
except the page images, which I looked at.

Method and limits: formatting rules were tested on **every** paragraph and caption programmatically; content was scanned against every
fact that changed in this session and against the project's measured figures; I did **not** proofread all 24,000 words, and I did not
re-verify the regulatory facts themselves. Pagination is from a LibreOffice render; Word may paginate slightly differently.

## A. Format against the template

### Passes (verified)
| Template rule | Result |
|---|---|
| A4; left 1.5 in, right 1 in, top 1 in, bottom 1 in | All sections conform |
| Times New Roman 12 pt throughout | 214 of 214 long body paragraphs |
| Justified, 1.5 line spacing | 214 of 214 |
| First paragraph of a chapter flush, later paragraphs indented one tab | 8 of 8 chapters (Chapter 4's second paragraph has no indent; check it) |
| Chapter heading 14 pt, CAPS, bold; sub-headings 12 pt, bold, no caps | 16 of 16 lines; 93 of 93 sub-headings |
| Figure captions below, "Fig. n.n Title Case", 10 pt; table captions above, "Table n.n Title Case", 10 pt | 11 of 11 figures and 34 of 34 tables |
| Figures centred | 11 of 11 |
| Order: cover, inner title, declaration, certificate, acknowledgement, executive summary, contents, lists, abbreviations, symbols, Ch.1-8, references, Appendix A | Matches |
| No template placeholder text left behind | None found |
| Roman page numbers from the cover page, cover unnumbered, numerals from Chapter 1 | Correct (ii-xiii, then 1-70) |
| At least 70 pages from Chapter 1 to References | **Exactly 70** (see risk below) |
| References in APA form and alphabetical | 24 of 24 |
| Lists match the real captions | 11 figures and 34 tables, none missing, none extra |

### Fails or incomplete (fix these)
| # | Template rule | What is wrong | Fix |
|---|---|---|---|
| F1 | Lists carry page numbers | **Every entry in the List of Figures and List of Tables shows "–"** | Fill from the final pagination (last step, section D) |
| F2 | Contents gives page numbers | **Chapter 2 is listed at page 10 but is on page 8; Appendix A is listed at 95 but is on page 71** in a 73-page body. Only Chapter 1 is right. Chapter 7 lists 5 of its 15 sections, Chapter 3 lists 4 of 9, Chapter 8 lists none of its 5 | Regenerate the Contents from the final pagination, with every section |
| F3 | "For Appendices, no page numbers" | **Appendix pages print 71, 72, 73** (the report has only two sections) | Insert a next-page section break before APPENDIX A, unlink its footer from the previous one, delete the page number |
| F4 | Executive Summary "not exceeding 200 words" | **259 words** | Replace with the 197-word version in section C |
| F5 | Acknowledgement thanks the Dean, Head, project coordinators | Dean is named; **the Head (Dr. Thanapal P), the MTech SE coordinators (Dr. Thilagavathi M, Dr. Brijendra Singh) and the SCORE coordinator (Dr. Karthikeyan P) are not** | Add them (text in section C) |
| F6 | Equations in Word's equation editor, numbered "(5.2)", cited "Eqn. 5.2" | **No equations at all.** And "Symbols and Notations" defines 8 symbols that **never appear in the body**: [f,u), w(I), C(D), H(.), h_n, sigma_n, tau, p-hat | Add the five equations in section C and cite them; or delete the unused symbols |
| F7 | APA citation | Chen & Guestrin (2016) and Hofmann (1994) are in the references but **never cited in the text**. Only 3 parenthetical APA citations were detected (narrative citations may be missed) | Cite XGBoost and German Credit where they are introduced, or remove the entries |

Risk: Chapter 1 to References is exactly 70 pages in this render. A 1-2 page difference in Word would put it under the template's minimum.
The new content in section C adds roughly two pages, which is the margin you want.

## B. Currency against the latest project state

### Stale figures and wording (find the text, replace it)
| Find | Replace with | Why |
|---|---|---|
| "587 collected", "587 cases", "587 test cases", "586 tests pass, 587 collected", "586 passing, 587 collected" (8 places) | **718 collected, 717 passing, one opt-in skipped** | the suite is 717 passed, 1 skipped |
| "Twenty-four defects", "Table 7.4 The Twenty-Four Defects", "24 defects documented", the "Defects found and fixed … 24" cell | **Twenty-five** (19 earlier plus six, A to F) | defect F, below |
| "five defects found in the audit pass", "Five further defects", "Defects A to E" | **six**, "A to F" | defect F |
| "11,091 lines of Python and Prolog" | **11,460** (the deck and README say "11,500") | measured by the same method |
| Latency "5.6 ms median, 6.5 ms at p95" (2 places) | Use **5.4 / 6.0** to match the README and the deck, or re-measure and change all three | three documents disagree. On a loaded machine I measured 6.9 / 8.4 on a varied 300-row sample |
| `resolve_ground` listing: `return model_top_driver, 'model_attribution', True` | `return (MODEL_FEATURE_TO_GROUND.get(model_top_driver, model_top_driver), 'model_attribution', True)` and one sentence on the mapping (defect E) | the code changed; the listing is the old version |
| Appendix A.2 payload: `"redressal_channel": "Banking Ombudsman under RB-IOS"` | `"RBI Ombudsman under the Reserve Bank - Integrated Ombudsman Scheme, 2026 (cms.rbi.org.in); District Level Consultative Committee"` | the 2026 scheme replaced the 2021 one on 1 July 2026; this is the real current output |
| Section 1.x "carried to the Banking Ombudsman" | "carried to the RBI Ombudsman" | same |
| Appendix A.1 command block and "586 pass" | `./demo.sh setup`, `./demo.sh check`, "717 passed, 1 skipped", and a note that the API tests need `httpx<0.28` | the setup changed this session |

### Overclaims the earlier review said a reader could disprove
| Find | Replace with |
|---|---|
| "a ledger that any party can verify offline" (Executive Summary) | "a ledger that a holder of the issuer's public key can verify" |
| "a record that a party outside the bank (or lender) can verify offline" (2 places, Chapter 8) | "a record that a party holding the issuer's public key can verify without the bank's model or data" |
| "100 of 100 detected" (objective O5 and the results) | add "by construction: edits by a party without the key" |
| Literature table, Sergot: "no temporal dimension and no mechanism for judging an act against the law of its own date" | "encodes the Act as it stood; does not address which version governed a particular decision" |

### Missing: the newest work and three honest limitations
These are in the README and the guide but not in the report.
1. **Defect F** (new rows for Tables 7.3 and 7.4 and a short paragraph; text below).
2. **Limitations section 7.5** says "Four limitations". It should say **seven**, adding: ledger truncation needs external anchoring; verification means
   Python today (RFC 8785 is planned; the signature is cryptographic, not statutory, and no non-repudiation is claimed); the farmer page cannot read its data when API keys
   are configured. Text below.
3. The Summary's "What remains" should mention external anchoring and the farmer-page link.

## C. Text to paste

**Executive Summary (197 words):**

Indian banking law protects the smallest farmers: the Reserve Bank of India's Master Circular on the Kisan Credit Card Scheme covers tenant farmers, oral lessees and share croppers by name. Yet the National Sample Survey 77th round shows a cultivator holding under one-hundredth of a hectare drawing 28.0 per cent of credit from institutions, against 80.5 per cent for a holder of four to ten hectares. Nothing checks whether a refusal obeyed the rule in force on the day it was taken.

KisanCert, a neuro-symbolic compliance auditor, closes that gap. A gradient-boosted model stands in for the lender's risk engine; an SWI-Prolog rule base encodes fourteen dated RBI instruments; a one-directional gate can stop an unlawful refusal but cannot create one. Each assessment is bound to a citable provision and written to a hash-chained, Ed25519-signed ledger that a holder of the issuer's public key can verify. A decision is judged against the law of its own date.

Twenty-two hand-written golden cases pass, the right provision governs at all 53 registry boundaries, and 717 automated tests pass. Twenty-five defects were found and fixed, including a shared-engine race, a certificate-forgery path and a request that could freeze the service.

**Acknowledgement, replace the Dean sentence with:** "My whole-hearted thanks to Dean Dr. Daphne Lopez, School of Computer Science Engineering and Information Systems; to the Head of the Department of Software and Systems Engineering, Dr. Thanapal P; to the MTech Software Engineering Project Coordinators, Dr. Thilagavathi M and Dr. Brijendra Singh; to the SCORE School Project Coordinator, Dr. Karthikeyan P; and to all faculty and staff for their continuous guidance throughout my course of study."

**Table 7.3, new row F:** "F | A single hostile request could freeze or kill the whole service. A NUL byte in a text field left a Prolog query unterminated; after any Prolog error the embedded SWI-Prolog enters its interactive debugger on the next call, which waits for the keyboard while holding the engine lock, or ends the process when no terminal is attached. Malformed bodies (NaN, an unpaired surrogate) and absurd numbers returned HTTP 500 | The debugger is disabled at engine start; control characters are escaped; facts are retracted in a finally block; a validation handler returns 422 without echoing the input; text and numeric fields are bounded. 87 hostile requests on two software stacks now give no server error. test_bad_input.py, 129 tests"

**Table 7.4, new row F:** "F | One hostile request could freeze or kill the service | Fuzzing the live API with hostile input"

**7.5 Limitations, add three bullets (and change "Four" to "Seven"):**
- "Tamper-evident, not tamper-proof. The ledger is hash-chained and signed, in the spirit of git and of the signed-checkpoint idea behind Certificate Transparency, but it has no Merkle proofs, monitors or witnesses. A holder of the issuing key could truncate it or re-issue a record; that is detectable only through copies held elsewhere or a head hash published outside the lender's control, which does not yet exist."
- "Verification today means Python. A reader needs the certificate, a public key they trust and the Python verifier; checking in another language needs RFC 8785 canonical JSON, which is planned. The signature is cryptographic, not a statutory electronic signature, and no claim of non-repudiation is made."
- "The farmer's page cannot read its data when API keys are configured. The page is public but the endpoints it calls are keyed. Making them public would let anyone read every certificate by counting, so the intended fix is an unguessable per-certificate link; it is not built, and two tests pin today's behaviour."

**Equations (type them in Word's equation editor; number and cite as shown).** They use the symbols already listed:
- Eqn. 3.1  in_force(I, D) ⇔ f_I ≤ D < u_I   (u_I may be open)
- Eqn. 3.2  C(D) = clause of the version I with the greatest f_I among { I in the family : in_force(I, D) }
- Eqn. 3.3  w(binding) = 3 > w(advisory) = 2 > w(policy) = 1
- Eqn. 5.1  h_n = H( seq_n ‖ app_n ‖ t_n ‖ payload_n ‖ h_(n−1) ),  h_0 = 0^64   (H is applied to the canonical JSON of those fields)
- Eqn. 5.2  σ_n = Sign_sk( h_n ),  valid iff Verify_pk( σ_n, h_n )
- Eqn. 5.3  act on ĉ = argmax_c P(c | x) only if ĉ ∈ {landholding, credit_score} and P(ĉ | x) ≥ τ, τ = 0.99; otherwise abstain
- Eqn. 7.1  the stand-in risk model refuses iff p̂ ≥ 0.5

Cite each one in the text ("In Eqn. 3.1 the variable f_I denotes …"). Cite Chen & Guestrin (2016) where XGBoost is introduced and Hofmann (1994) where German Credit is introduced.

## D. Order of work (so nothing has to be redone)

1. Edit the **content** first (section B and C). It changes the length.
2. Add the Appendix section break (F3).
3. Re-render the PDF, then fill **the Contents, List of Figures and List of Tables page numbers last** (F1, F2). I can do this step by script.
4. Re-check the Chapter 1 to References count is 72 or more, and that the Appendix pages print no number.

Edit either in Word or in the builder scripts (`docs/report_*.py`), **not both**, or the next rebuild will undo the Word edits.

## What was not changed

The other session's commit `f363cdb` and the unused legacy builder modules (`report_ch1_2.py`, `report_ch3_4.py`, `report_ch5_6.py`, `report_ch7_8.py`, `report_final_add.py`).
