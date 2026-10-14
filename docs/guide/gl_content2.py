"""Layers 2-6 and the evidence."""
from gl_common import *  # noqa: F401,F403
from gl_common import fx


def part2():
    s = []
    # ------------------------------------------------------------------ L2
    s += H1("Layer 2: the symbolic engine and the dated registry")
    s.append(P("Layer 2 answers: <b>is that reason allowed, under the law that was in force on that day?</b> This is the heart of the project. "
               "The RBI's rules are written as <b>executable logic</b> in a language called Prolog, and each rule resolves to a real, citable circular.", "lead"))
    s += H2("2.1  Why logic, and why Prolog?")
    s.append(P("Most software states <i>procedures</i>: do this, then that. Legal rules are not procedures; they are <i>relations</i>: “a farmer is eligible if "
               "they are a tenant farmer”. In <b>Prolog</b> you write what is true, and the engine works out the consequences and can show its reasoning. "
               "That reasoning trail is what lets a certificate say <i>why</i>. A rule from the project, simplified:"))
    s.append(Code("violation(F, Clause, 'Entitled farmer without land title denied on landholding') :-\n"
                  "    psl_entitled(F),                      % is the farmer entitled?\n"
                  "    farmer_category(F, C), landless_category(C),\n"
                  "    bank_decision(F, deny),               % did the bank refuse?\n"
                  "    deny_driver(F, landholding),          % on the ground of landholding?\n"
                  "    \\+ bad_repayment_capacity(F),         % and there is no genuine repayment problem\n"
                  "    app_clause(F, kcc_eligibility, Clause)."))
    s.append(P("Read aloud: <i>“it is a violation if the farmer is entitled, is in a landless category, was refused, the reason was landholding, and there is no genuine "
               "repayment problem.”</i> The rule base is <font name='Mono'>src/rules/kcc_psl.pl</font> (about 620 lines). It was written down from the circulars, "
               "not learned from data, so it always gives the same answer for the same facts."))
    s += Callout("words", ["The neural model is like an experienced loan officer with a gut feel for risk. The symbolic layer is the rulebook on the desk. "
                           "The project's claim: <b>the gut feel must not be allowed to override the rulebook</b>, and today nothing checks that it hasn't."])
    s += H2("2.2  How Python talks to Prolog")
    s.append(P("<font name='Mono'>src/rules/engine.py</font> wraps SWI-Prolog through a library called <b>pyswip</b>. For each application it:"))
    s += Nl(["takes the engine's lock (below) and checks the decision date is written exactly <font name='Mono'>YYYY-MM-DD</font> (or raises <font name='Mono'>InvalidDecisionDate</font>);",
             "asserts 17 kinds of fact about the application: occupation, farmer_category, kcc_registered, crop, activity, landholding, loan_amount, credit_score, prior_default, dti, bank_decision, deny_driver, collateral_demanded, rate_charged, repaid_on_time, state, decision_date;",
             "asks Prolog for the controlling clause, every violation, the effective interest rate, and the explanation atoms;",
             "resolves each clause to its instrument (citation, issue date, weight, source status);",
             "retracts all the facts, so one engine safely serves many requests, one at a time."])
    s += Callout("bug", ["<b>One engine, one lock.</b> The embedded SWI-Prolog engine is a single shared object, and every audit asserts its facts under the same name. "
                         "Found by the pre-review audit: with two threads auditing at once, <font name='Mono'>NestedQueryError</font> (“the last query was not closed”) came back on 299 of 300 audits, "
                         "and with four or more threads the calls never returned. Fixed in <font name='Mono'>src/rules/engine.py</font> with one re-entrant lock around every engine call, "
                         "and pinned by <font name='Mono'>tests/test_engine_concurrency.py</font>, which runs the threads in a child process so a hang cannot freeze the test run. "
                         "The price is that audits run one after another, which at about 5 ms each is not a limit that matters here."], "FOUND AND FIXED")
    s += Callout("limit", ["If Prolog ever returns no controlling clause, the engine <b>raises an error</b> (<font name='Mono'>EntitlementDerivationError</font>) instead of "
                           "quietly substituting a default. An earlier version silently fell back to the lender's own credit policy, putting a wrong basis on the certificate. "
                           "That pattern, a silent fallback where there should be a refusal, shows up in four of the project's nineteen defects."])
    s += H2("2.3  The dated instrument registry")
    s.append(P("Laws change. The collateral-free limit was ₹1,00,000 from 2010, ₹1,60,000 from February 2019 and ₹2,00,000 from January 2025. "
               "So a decision must be judged against the law <b>on the day it was made</b>, not today's law. Every instrument in the registry carries the dates it was in force:"))
    s.append(Code("instrument('COLL-19', 'RBI/2018-19/118', '2019-02-07', '2019-02-07', '2025-01-01', binding, verified).\n"
                  "instrument('COLL-24', 'RBI/2024-25/96', '2024-12-06', '2025-01-01', open, binding, verified)."))
    s.append(P("The fields are: tag, citation, date issued, <b>in force from</b>, <b>in force until</b> (or <i>open</i>), legal weight, source status."))
    s += Callout("words", ["Like knowing which edition of a textbook was prescribed in which year. You do not mark a 2024 exam against the 2026 syllabus."])
    s.append(timeline())
    s.append(P("Figure 4. Every encoded instrument and the dates it was in force. Green bars are RBI instruments; orange bars are State advisories. The three dashed lines are "
               "dates used elsewhere in this guide. Drawn from the registry in <font name='Mono'>kcc_psl.pl</font>.", "cap"))
    s.append(T([["Tag", "What it is", "In force", "Weight"],
                ["COLL-10", "Waiver of margin/security for agricultural loans, RPCD.PLFS.BC.No.85/05.04.02/2009-10 (₹1,00,000)", "2010-06-18 → 2019-02-07", "binding"],
                ["PSL-16", "Priority Sector Lending Master Direction, RBI/FIDD/2016-17/33", "2016-07-07 → 2020-09-04", "binding"],
                ["KCC-MC", "Master Circular, Kisan Credit Card scheme, RBI/2018-19/10 (para 4 eligibility, para 12 security)", "2018-07-04 → 2027-01-01", "binding"],
                ["COLL-19", "Collateral-free agricultural loans, RBI/2018-19/118 (₹1,60,000)", "2019-02-07 → 2025-01-01", "binding"],
                ["KA-ADV", "Karnataka Finance Dept letter to the SLBC: no credit scores for farm loans", "2020-01-01 →", "state advisory"],
                ["PSL-20", "PSL Directions 2020", "2020-09-04 → 2025-04-01", "binding"],
                ["MISS-2425", "Modified Interest Subvention Scheme FY 2024-25, RBI/2024-25/59", "2024-04-01 → 2025-04-01", "binding"],
                ["MH-ADV", "Maharashtra government direction on CIBIL for crop loans", "2024-06-25 →", "state advisory"],
                ["COLL-24", "Collateral-free agricultural loans, RBI/2024-2025/96 (₹2,00,000)", "2025-01-01 →", "binding"],
                ["PSL-25", "PSL Directions 2025, RBI/FIDD/2024-25/128, FIDD.CO.PSD.BC.13 (para 9.1(A)(v), para 9.4)", "2025-04-01 →", "binding"],
                ["MISS-2526", "Modified Interest Subvention Scheme FY 2025-26, RBI/2025-26/193", "2025-04-01 →", "binding"],
                ["KCC-D26", "RBI [Commercial Banks - Kisan Credit Card (KCC) Scheme] Directions, 2026, RBI/FIDD/2026-27/402. Takes over eligibility from 1 Jan 2027, with no code change", "2027-01-01 →", "binding"],
                ["LENDER", "Not law: the lender's own credit policy, recorded so prudential refusals cite a named basis and not a statute", "always", "lender policy"],
                ["REGISTRY", "Not an instrument: marks a decision where nothing was in force, so the record says so instead of borrowing a provision", "always", "none"]],
               [22, 94, 38, 20], mono_cols=(0,)))
    s += H3("Rule families: versions of the same rule")
    s.append(P("A <b>rule family</b> groups the successive versions of one rule. The registry has seven: <font name='Mono'>kcc_eligibility</font>, "
               "<font name='Mono'>psl_farm_credit</font>, <font name='Mono'>psl_smf</font>, <font name='Mono'>collateral_free</font>, "
               "<font name='Mono'>collateral_breach</font>, <font name='Mono'>subvention</font> and <font name='Mono'>rate_breach</font>, and every one has more than one version. "
               "For a given date, <b>the version whose instrument was in force and took effect most recently governs</b>."))
    s += Callout("example", ["<b>Same farmer, two dates.</b> Ramesh's case judged on <b>1 Jan 2018</b> (the registry's KCC instrument is the Master Circular of July 2018, so it holds no KCC rule on that date): "
                             "outcome <i>deny</i>, bound to <font name='Mono'>PSL-16/farm-credit</font>, no breaches. Judged on <b>1 Sep 2026</b>: "
                             "<i>mandatory_review</i>, bound to <font name='Mono'>KCC-MC/4</font>, breach recorded. Nothing about the farmer changed; only the day, and with it what the registry holds. "
                             "On the 2018 date, only 4 of the 14 registry entries were in force, and none of them was a KCC eligibility rule (a 2017 Master Circular with the same paragraph 4 is not encoded).",
                             "A second example: a ₹1,80,000 collateral demand is <b>lawful</b> judged in June 2024 (the ceiling was ₹1,60,000, so the loan was above it) "
                             "and a <b>breach</b> judged in September 2026 (the ceiling is now ₹2,00,000)."])
    s += H3("The registry is data, not program")
    s.append(P("Instruments are stored as <i>dynamic</i> facts, so a new circular can be added to the registry at run time and takes effect on its own date: "
               "no rule is rewritten and no model retrained. Evaluation Part F proves the consequence: add an instrument effective <i>after</i> a decision date and the original "
               "assessment reproduces byte for byte. That is what makes a certificate re-checkable years later."))
    s += H2("2.4  The rules, in plain words")
    s.append(T([["Rule", "In plain words", "Source"],
                ["Eligibility", "The KCC scheme covers owner cultivators, <b>tenant farmers, oral lessees and share croppers</b>, and members of self-help groups (SHG) or joint-liability groups (JLG). Not having land in your own name is therefore not a lawful ground to refuse. The three “landless categories” are tenant farmer, oral lessee, share cropper.", "KCC-MC para 4"],
                ["Priority-sector entitlement", "Farm credit to an individual farmer in crop production, animal husbandry, fisheries or other allied activity counts as priority-sector lending. There is <b>no per-borrower amount cap</b> and it <b>does not require a KCC</b>.", "PSL-25 para 9.1(A)(v)"],
                ["Small and marginal farmer", "Up to 1 hectare is marginal; over 1 and up to 2 hectares is small. Landless categories count only if their share of land is within 2 hectares. Loans up to ₹2,50,000 for allied activity count with no land test at all.", "PSL-25 para 9.4"],
                ["Collateral-free loans", "Agricultural loans up to the ceiling need no collateral: ₹1,00,000 (from 2010), ₹1,60,000 (from Feb 2019), ₹2,00,000 (from Jan 2025).", "COLL-10 / 19 / 24"],
                ["Interest subvention (MISS)", "KCC-linked short-term loans up to ₹3,00,000 (₹2,00,000 for allied-only activity) carry a 7% concessional rate; a 3% prompt-repayment incentive makes it <b>4%</b> effective if repaid on time.", "MISS-2425 / 2526"],
                ["Prudential grounds", "A genuine prior default, or debt-to-income above 0.60, lawfully supports a refusal. This is the lender's own policy, not law.", "LENDER"],
                ["State overlay", "In Karnataka and Maharashtra only, an entitled farmer may not be refused on a credit-score ground while the State's advisory is in force.", "KA-ADV, MH-ADV"]],
               [32, 112, 30], bold_first=True))
    s += H3("The four violations")
    s.append(T([["", "It is a breach when…", "Clause it cites"],
                ["V1", "Collateral was demanded on a loan at or below the collateral-free ceiling. <b>Whether or not the loan was approved.</b>", "COLL-xx/collateral-demand"],
                ["V2", "An entitled farmer in a landless category was refused on the ground of landholding, with no genuine repayment problem.", "KCC-MC/4 (or KCC-D26/eligibility)"],
                ["V3", "An entitled farmer was refused on a credit-score ground, in Karnataka or Maharashtra, while that State's advisory was in force, with no genuine repayment problem.", "KA-ADV / MH-ADV"],
                ["V4", "Interest was charged above the 7% concessional rate on a subvention-eligible loan.", "MISS-xxxx/rate-overcharge"]],
               [10, 112, 52], bold_first=True))
    s += H3("Which provision “controls”? The order of resolution")
    s.append(P("Several breaches can hold at once, so the rule base also names the <b>controlling clause</b>: the single provision that settles the decision under audit. It picks, in this order:"))
    s += Nl(["a genuine prudential ground (prior default, or DTI above 0.60), which lawfully supports a refusal → <i>deny</i>, clause <font name='Mono'>PRUDENTIAL/repayment-capacity</font>;",
             "a breach that makes the refusal unlawful (V2 or V3) → <i>mandatory_review</i>;",
             "any other breach on a refusal → <i>mandatory_review</i>;",
             "an entitled farmer refused on a ground the rules permit → <i>deny</i> stands, with the entitlement (<font name='Mono'>PSL-xx</font>) recorded as the controlling provision;",
             "an approval of an entitled farmer → <i>approve</i>, clause <font name='Mono'>PSL-xx</font>; or <font name='Mono'>REGISTRY/no-instrument-in-force</font> if nothing governed that day;",
             "otherwise ordinary creditworthiness (<font name='Mono'>RETAIL/creditworthiness</font>): deny if the score is under 600, else approve."])
    s.append(P("A provision's <b>weight</b> records how strong its authority is: <b>binding</b> (an RBI direction) outranks <b>state advisory</b> outranks "
               "<b>lender policy</b> outranks <b>none</b>. The certificate and the console both show it, so a reader can see when a conclusion rests on something weaker "
               "than an RBI direction. “Unlawful denial” is simply: the bank said <i>deny</i>, but the controlling provision says the lawful outcome is not <i>deny</i>. That flag drives the gate."))
    s += H2("2.5  Making it safe to feed with real input")
    s += Bl(["<b>Injection-proof facts.</b> Prolog facts are built as text, so a state typed as “Jammu's” once broke the parser. Every value now goes through one function that escapes it. There are 36 tests for this.",
             "<b>Strict dates.</b> Dates are compared as text, which is correct only for ISO format. <font name='Mono'>01/09/2026</font>, the ordinary Indian way to write a date, sorts before every instrument, meaning no law in force and a tenant farmer left refused, without any error. Now anything that is not exactly <font name='Mono'>YYYY-MM-DD</font> with ordinary digits is refused (HTTP 422 at the API). "
             "The test is a pattern match, not Python's <font name='Mono'>date.fromisoformat</font>: from Python 3.11 that function also accepts <font name='Mono'>20260901</font> and <font name='Mono'>2026-W36-2</font>, which would have let a differently written date through the guard (pre-review defect D).",
             "<b>Cited, or says it is not.</b> Every clause resolves to its instrument. Where a paragraph number was never verified, the clause id says so (<font name='Mono'>KCC-D26/eligibility</font>) instead of inventing one."])
    s += Callout("why", ["The project verified every encoded rule against the text of the circular it cites: of 25 items, <b>23 matched exactly and 2 did not</b>. "
                         "Both were corrected (a dropped qualifier in PSL para 9.4(iii), and an open list wrongly closed in the MISS sub-limit). The comparison, with quotations, is in "
                         "<font name='Mono'>docs/RULE_PROVENANCE.md</font>."])

    # ------------------------------------------------------------------ L3
    s += H1("Layer 3: the gate")
    s.append(P("Layer 3 answers: <b>if the reason is not allowed, stop the refusal.</b> It is short, and its most important property fits in one line:", "lead"))
    s += Callout("why", ["<b>The gate can stop a refusal. It can never create one.</b> No code path turns an approval into a refusal, so it cannot create a refusal the lender did not issue itself. "
                         "That is a <b>design invariant</b> of the control flow, not a statistical property, and its only possible cost to an applicant is the delay of a human review."])
    s.append(gate_table())
    s.append(Spacer(1, 6))
    s.append(P("An early version made the final outcome equal to the lawful outcome unconditionally. So where a bank had <i>approved</i> a loan and a prudential ground happened to "
               "hold, the auditor turned the approval into a refusal. That is wrong twice over: a bank may lend to whomever it likes, and a permitted reason to refuse never "
               "<i>requires</i> a refusal. It was fixed and is now a golden case (G19), an evaluation measure (“Approvals never worsened”, 665 of 665 on the corpus), and a property test "
               "that tries thousands of generated applications, banks, grounds and dates (<font name='Mono'>test_the_gate_never_worsens_an_applicant</font>). A companion test confirms the same property catches the original bug when it is put back."))
    s += H3("Where the farmer is told to go")
    s.append(P("Whatever the outcome, the gate also records the <b>redressal channel</b>: where the farmer can take the certificate. The default is the <b>RBI Ombudsman under the "
               "Reserve Bank - Integrated Ombudsman Scheme, 2026</b> (cms.rbi.org.in), which replaced the 2021 scheme on 1 July 2026; some provisions add a second forum. "
               "The channel is <i>named</i>, never promised: the Ombudsman does not overturn a refusal on request, and clause 10(2)(a) of the scheme excludes complaints about a bank's commercial judgment."))
    s.append(T([["If the controlling clause is…", "Redressal shown"],
                ["KCC-MC/4, KCC-MC/12.2, KCC-D26/eligibility", "RBI Ombudsman; District Level Consultative Committee"],
                ["KA-ADV/… or MH-ADV/…", "RBI Ombudsman; State Level Bankers Committee of that State"],
                ["COLL-xx/… (collateral)", "RBI Ombudsman; NABARD grievance cell"],
                ["MISS-xxxx/… (interest)", "RBI Ombudsman; the lending bank's nodal officer"],
                ["PSL-xx, PRUDENTIAL, RETAIL, REGISTRY", "RBI Ombudsman"]],
               [70, 104], mono_cols=(0,)))
    s += Callout("limit", ["The gate acts on the ground the lender <i>states</i>. A lender that wants to refuse unlawfully can simply record a different, permitted ground "
                           "(for example <i>insufficient_income</i> instead of <i>no_land_title</i>) and the refusal will stand. The file-check in 1.4 catches some of these "
                           "(a stated default against an applicant with none) but not all. The system audits what the bank <i>says</i>, not what it <i>did</i>."])

    # ------------------------------------------------------------------ L4
    s += H1("Layer 4: the certificate")
    s.append(P("Layer 4 answers: <b>how do we record the outcome so it cannot be quietly changed?</b> Each audited decision becomes a <b>certificate</b> written to a hash-chained, signed ledger that the program only ever appends to. "
               "A certificate is hash-chained and digitally signed.", "lead"))
    s += H2("Hash chain and signature, from scratch")
    s += Callout("words", ["A <b>hash</b> is a fingerprint of some data: a short code that changes completely if even one character of the data changes. "
                           "A <b>hash chain</b> is a register where each page quotes the previous page's fingerprint, like a bound ledger where every page cites the last page's serial number. "
                           "Tear out or alter a page and every page after it stops matching. A <b>digital signature</b> is the issuer's seal on top: it can be made only with a secret key and "
                           "checked with a public one."])
    s.append(chain_diagram())
    s.append(P("Figure 5. The ledger as a chain. The first record's <font name='Mono'>prev_hash</font> is 64 zeros, the genesis value.", "cap"))
    s += H3("Exactly what is hashed and signed")
    s += Nl(["Build the <b>payload</b>: 35 fields of the audit result, plus <font name='Mono'>model_version</font> (“risk_xgb.v1”), <font name='Mono'>rulebase_version</font> (“kcc_psl.v3”) and <font name='Mono'>issuer_key_id</font>: 38 in all.",
             "Serialise <i>{seq, app_id, issued_at, payload, prev_hash}</i> as <b>canonical JSON</b> (keys sorted, no spaces, and a whole-number decimal such as <font name='Mono'>0.0</font> written as <font name='Mono'>0</font>, as RFC 8785 does) so the same data always gives the same bytes in any language.",
             "<b>hash</b> = SHA-256 of those bytes.",
             "<b>signature</b> = an Ed25519 signature over the hash.",
             "Store it in a SQLite ledger (<font name='Mono'>data/ledger.db</font>). Each new record uses the previous record's hash as its <font name='Mono'>prev_hash</font>. "
             "Reading the last record, numbering the next and inserting it happen under one lock, so two simultaneous audits cannot take the same sequence number."])
    s += Callout("bug", ["<b>Two defects here were found by running the program, not by reading it.</b> <b>(1) Sequence collision.</b> Without the lock, 2 of 30 live audits from 16 concurrent clients "
                         "returned HTTP 500 (<font name='Mono'>UNIQUE constraint failed: certificates.seq</font>). The primary key had stopped the chain forking; the lock stops the request failing "
                         "(<font name='Mono'>tests/test_ledger_concurrency.py</font>). A second server process on the same database is still protected only by the primary key. "
                         "<b>(2) Number types.</b> <font name='Mono'>landholding_hectares</font> is <font name='Mono'>0.0</font> for every landless applicant, the case the system exists for. "
                         "Python writes that as <font name='Mono'>0.0</font>, JavaScript as <font name='Mono'>0</font>. The console re-serialised the certificate before sending it to Verify, "
                         "so the recomputed hash differed and the flagship certificate was reported <b>Altered</b>. Fixed (upstream commit 25d61e2) by folding whole-number decimals to integers before hashing, "
                         "so the canonical bytes no longer depend on which language produced them. The first edition of this guide recorded exactly this failure on three presets. "
                         "<b>A consequence, and its fix.</b> The change altered the bytes that are hashed, so a ledger written <i>before</i> it failed verification: every landless applicant's old record was reported <b>Altered</b>, "
                         "and the Ledger tab said CHAIN BROKEN. (I reproduced it by signing certificates the old way and checking them with the new verifier.) The verifier now recognises a record whose hash was computed "
                         "under <i>either</i> encoding, reports how many records used the original one, and warns on each. The two encodings differ only in how a whole-number decimal is written, "
                         "so a changed value still changes the hash under both, and the signature is checked as before. New records are signed in the folded form only "
                         "(<font name='Mono'>tests/test_legacy_encoding.py</font>)."], "FOUND AND FIXED")
    s += H3("What is in a certificate's payload")
    s.append(T([["Group", "Fields (all inside the signed payload)"],
                ["The outcome", "final_decision, bank_decision, decision_source (lender_supplied or model_simulated), gated, gate_rationale, redressal_channel, unlawful_denial"],
                ["The law applied", "controlling_clause, citation, citation_date, authority_weight, source_status, governing_clauses (all seven families), decision_date, <b>law_as_at</b>, violations"],
                ["The test", "predicate, observed, threshold, margin"],
                ["The ground", "ground, <b>ground_source</b>, <b>ground_inferred</b>, ground_supported, ground_support_note, recorded_reason_code (the bank's own words, kept as written), model_top_driver"],
                ["The facts established", "kcc_eligible, kcc_scheme_loan, psl_entitled, collateral_free, subvention_eligible, small_or_marginal, landholding_hectares, effective_rate"],
                ["Stamps", "model_version, rulebase_version, issuer_key_id (inside the payload, so a record cannot later be re-attributed to a different key)"]],
               [34, 140], bold_first=True))
    s.append(P("Three fields carry the <i>honesty</i> of the record rather than its content: <b>ground_source</b> and <b>ground_inferred</b> (was the ground the lender's own recorded reason, or a guess?), "
               "and <b>law_as_at</b> (which day's law was applied?). A reader who cannot see those cannot tell how much the certificate is worth."))
    s += H2("Signing keys are dated too")
    s.append(P("A certificate is meant to be checked years later by someone who was not there. That only works if the checker knows whether the signing key was the authority's and whether it "
               "was still trustworthy that day. So the <b>key registry</b> has the same shape as the instrument registry: an identifier, a validity window, a status."))
    s.append(T([["Key status", "Meaning", "Effect on old certificates"],
                ["active", "The key currently used to sign", "none"],
                ["superseded", "Closed by a routine rotation (<font name='Mono'>rotate_key</font>). Rotation is not a statement that the key was compromised", "still verify; the reader is told it was routine"],
                ["revoked", "Marked untrustworthy, with a date and a reason (<font name='Mono'>revoke_key</font>)", "still verify cryptographically, but the verifier <b>warns</b> with the date and reason"]],
               [26, 90, 58], mono_cols=(0,)))
    s.append(P("Private keys live as PEM files in <font name='Mono'>keys/</font> (permissions 0600, git-ignored, never committed); only public keys are listed by the API. "
               "A ledger from before keys were dated adopts its old key under the name <font name='Mono'>legacy</font> instead of orphaning its records."))
    s += Callout("limit", ["The certificate shows that <b>a record has not been changed since it was issued, by anyone who cannot re-sign the chain</b>. It does not prove the facts entered were true, "
                           "and it assumes the issuing key was held honestly (the key registry at least lets a reader see whether it was revoked). "
                           "<b>It does not stop the ledger's keeper truncating the ledger, or re-issuing a record under the same sequence number.</b> Detecting that needs copies held by someone else, "
                           "or a head hash published outside the lender's control; neither exists yet. If the lender runs the instance, the lender is the adversary this does not defend against. "
                           "The ledger is signed and hash-chained, in the spirit of git and of the signed checkpoints behind Certificate Transparency, but it has no Merkle inclusion proofs, no independent monitors and no witnesses."])

    # ------------------------------------------------------------------ L5
    s += H1("Layer 5: verification")
    s.append(P("Layer 5 answers: <b>can a reader check a certificate later, without the bank?</b> Yes, provided they hold a key they trust. To verify one you need <b>the certificate and a 32-byte public key "
               "that you trust</b>, obtained somewhere other than the certificate itself. No access to the bank's model, its training data or the rule base is needed. "
               "In practice today that means a Python caller; the console verifies on the server.", "lead"))
    s.append(T([["Function (src/cert/verify.py)", "What it needs", "What it does"],
                ["verify_certificate(cert, pubkey)", "the certificate and one public key", "recomputes the hash from the certificate's own fields, then checks the Ed25519 signature"],
                ["verify_certificate_against_registry(cert, db, pinned_pubkey_hex=None)", "the ledger's key table, or a key the caller pins", "the same, finding the signing key by the id inside the signed payload, and reporting its status (active, superseded, revoked, pinned, pre-registry or unknown)"],
                ["verify_chain(db)", "the whole ledger", "re-walks every record: each prev_hash must equal the true previous hash, every hash and signature must be valid; reports the first broken link"]],
               [66, 38, 70], mono_cols=(0,)))
    s += H2("Whose key? The verifier never trusts the certificate's own")
    s.append(P("A certificate also prints a public key (<font name='Mono'>issuer_pubkey</font>). It would be natural to verify against it, and the first version did, whenever the registry did not know the key id. "
               "That is a forgery recipe: anyone can generate their own key, sign a fake certificate with it, print that key on it, and be told <b>intact</b>. "
               "Found by the pre-review audit (defect B) and fixed. The key now comes from exactly two places:"))
    s += Nl(["the <b>key registry of the ledger</b> being checked, looked up by the key id inside the signed payload; or",
             "a <b>pinned key</b> the reader supplies out of band: <font name='Mono'>?pinned_pubkey=&lt;64 hex characters&gt;</font> on <font name='Mono'>/api/verify</font>, or <font name='Mono'>pinned_pubkey_hex=</font> in Python. "
             "That key is the reader's own trust anchor, and the result says so."])
    s.append(P("If neither is available the answer is <b>UNVERIFIED</b>, and the verifier says it did not use the key printed on the certificate. "
               "A certificate cannot vouch for its own key. The <font name='Mono'>key_status</font> in the answer is one of: "
               "<font name='Mono'>active</font>, <font name='Mono'>superseded</font>, <font name='Mono'>revoked</font> (from the registry), "
               "<font name='Mono'>pinned</font> (the reader's key), <font name='Mono'>pre-registry</font> (an old record that names no key, matched against keys the ledger holds) or "
               "<font name='Mono'>unknown</font> (nothing trusted)."))
    s += H2("Three verdicts, and what each can and cannot show")
    s.append(T([["Verdict", "What it means", "In the console"],
                ["intact", "The contents match the hash and the signature verifies under a key this verifier trusts", "“Valid — the record has not been altered since issue.” (green)"],
                ["altered", "The hash does not match the contents: the record was edited after issue", "“Altered — hash mismatch…” (red)"],
                ["unattributable", "<b>UNVERIFIED.</b> The contents match the hash, but no key this verifier trusts verifies the signature", "“Unverified — the contents match the hash, but no key this verifier trusts…” (amber)"]],
               [30, 86, 58], mono_cols=(0,)))
    s += Callout("why", ["“Altered” is a finding about the bytes. “Unattributable” is a statement about what <i>this verifier</i> can establish with the keys it has. Reporting the second as the first would tell a "
                         "grievance officer a record had been tampered with when all that was lost was the issuer's key (defect 14). "
                         "But the reverse mistake is worse, and the first edition of this guide described the verdict that way: <b>“nothing was altered” is not a safe reading of “unattributable”.</b> "
                         "A hash is not a keyed check; anyone who edits a record can recompute its hash. So an unattributable record may be a genuine one whose key is missing, "
                         "or a forgery, and the verifier cannot tell which. That is why it is now worded “unverified”, and why the name <font name='Mono'>unattributable</font> is kept only because callers match on it."])
    s += H3("Walking the whole chain")
    s.append(P("<font name='Mono'>verify_chain</font> also handles old records that name no key: it tries every key the ledger holds and reports those as “unattributed” "
               "rather than calling the ledger broken. The Ledger tab on the website runs exactly this, and prints <b>CHAIN INTACT</b> or <b>CHAIN BROKEN</b> with each problem listed. "
               "Records signed before whole-number decimals were folded verify under the original encoding, and an amber note counts them (<font name='Mono'>n_legacy_encoding</font>). "
               "One limit remains: an old record whose <font name='Mono'>0.0</font> has been rewritten as <font name='Mono'>0</font> by something with one number type has lost its original bytes and cannot verify. "
               "It verifies wherever its decimals arrive as written: the chain walk, the farmer's page, a direct post of the stored JSON."))
    s.append(P("In the evaluation, <b>tamper detection is 100/100</b>: of 100 certificates with one field changed, every change was caught. "
               "That follows from SHA-256 and Ed25519 by construction, so it is a regression check and not a finding. It does not test truncating the ledger, re-issue by the key holder, or checking in another language."))

    # ------------------------------------------------------------------ L6
    s += H1("Layer 6: the interfaces")
    s.append(P("Layer 6 answers: <b>how do the two kinds of people who need this actually use it?</b> One backend (FastAPI), two pages, five languages.", "lead"))
    s += H2("6.1  The API")
    s.append(T([["Endpoint", "What it does", "Open?"],
                ["GET /", "serves the caseworker console", "yes"],
                ["POST /api/audit", "audits one application and issues a certificate; returns both", "key"],
                ["POST /api/verify", "verifies a certificate object; the key comes from the registry, or from <font name='Mono'>?pinned_pubkey=</font>, never from the certificate", "key"],
                ["GET /api/ledger/verify", "re-walks the whole chain", "key"],
                ["GET /api/instruments?on_date=", "the registry as at a date, with what governed", "key"],
                ["GET /api/keys", "the issuing keys with their status (public keys only)", "key"],
                ["GET /api/reason-codes", "the sixteen reason codes and the ground each maps to", "key"],
                ["GET /api/calibration", "the published tables the corpus is drawn from", "key"],
                ["GET /api/audit-log", "who asked what and what the auditor answered", "key"],
                ["GET /api/certificate/{n}?lang=", "one certificate with its plain-language rendering", "key"],
                ["GET /api/qr/{n}", "an SVG QR code pointing at the farmer's page for that certificate", "key"],
                ["GET /certificate/{n}", "the farmer-facing page", "<b>yes: public</b>"],
                ["GET /api/health", "liveness", "yes"]],
               [56, 94, 24], mono_cols=(0,)))
    s += H2("6.2  Access control, rate limit, audit log")
    s += Bl(["<b>Keys.</b> Callers send an <font name='Mono'>X-API-Key</font> header. Keys are read from the environment variable <font name='Mono'>KISANCERT_API_KEYS</font> (format <font name='Mono'>caseworker:secret</font>, comma-separated) and are never written to a file. A test fails if a literal key is ever committed.",
             "<b>Open by default.</b> With no keys configured the service runs open, attributes every request to “anonymous”, and says so loudly on startup. That is right for a demo and wrong for a deployment.",
             "<b>Rate limit.</b> A per-caseworker token bucket (60 requests a minute, burst of 20 by default, settable with <font name='Mono'>KISANCERT_RATE_PER_MINUTE</font> and <font name='Mono'>KISANCERT_RATE_BURST</font>) so one client cannot monopolise the single Prolog engine, which now serves one request at a time behind its lock. Exceeding it returns HTTP 429.",
             "<b>Audit log.</b> Every audit request is recorded (time, caseworker, client, application, date judged, outcome, clause, whether gated, certificate number) in <font name='Mono'>data/api_audit.db</font>. A system whose purpose is to make lending accountable cannot itself be unaccountable.",
             "<b>Error codes.</b> 401 no valid key; 429 rate limited; 422 a date that is not exactly YYYY-MM-DD, a malformed pinned key, or a thing that is not a certificate; 404 no such certificate."])
    s += H2("6.3  Five languages, with the citation never translated")
    s.append(P("<font name='Mono'>src/api/explanations.py</font> turns a certificate payload into plain language in <b>English, Hindi, Kannada, Marathi and Tamil</b> (the three States with documented credit-score incidents, plus Hindi). "
               "Two rules govern all of it:"))
    s += Bl(["<b>The citation is never translated.</b> Clause identifiers, circular numbers and instrument titles stay in English exactly as the RBI published them. A translated circular number is worse than useless to the officer who must look it up.",
             "<b>The translations are not verified.</b> They were produced without a native speaker's review, and every non-English page carries a visible notice saying so. English is authoritative."])
    s.append(P("It translates: the outcome headlines, the meaning of the controlling provision, the meaning of each breach, the labels on the page, the sixteen reason-code phrasings, and "
               "the note that explains when a ground was read from free text. For a classified reason the page shows <b>the bank's own words, in quotation marks</b>, "
               "never our paraphrase, and then says in the reader's language that the category was an automated reading that may be wrong."))
    s += H2("6.4  Two pages for two readers")
    s.append(T([["", "Caseworker console", "Farmer's certificate page"],
                ["Address", "/", "/certificate/&lt;n&gt;"],
                ["Reader", "A grievance-desk officer or a lender: the people who hold the inputs", "The person the certificate is about, carrying it to a forum"],
                ["Style", "Dense: clause ids, registry, ledger, audit log", "Plain language, large type for a phone held outdoors, printable"],
                ["Language", "English", "English, Hindi, Kannada, Marathi, Tamil"],
                ["Access", "Open unless API keys are set", "Public: no key needed to read it"]],
               [26, 74, 74], bold_first=True))
    s.append(P("Both are covered in detail in Part 2."))

    # ------------------------------------------------------------------ Evidence
    s += H1("The evidence: how do we know it works?")
    s.append(P("Six evaluation tracks, three kinds of test, and a list of defects the project found in itself. They do not carry equal weight, and the project's documents say which "
               "matter. Run the harness with <font name='Mono'>python3 -m eval.evaluate</font>.", "lead"))
    s.append(T([["Track", "What it checks", "Result at this commit", "Weight"],
                ["A  Golden cases", "22 cases hand-written from the circular text, independent of the data generator, so the engine can genuinely fail them", "22 / 22", "<b>the meaningful test</b>"],
                ["B  Corpus (1,000 of 5,000)", "Run twice over the same rows. B1: lender's decision and reason code supplied (the deployment path). B2: neither supplied, ground read off the model", "B1: 100% on all nine measures. B2: about 75% ground match, about 95% clause binding", "consistency check"],
                ["C  Tamper", "Change one field in 100 certificates; is every change caught?", "100 / 100", "true by construction: a regression check"],
                ["D  Law in force", "Is the right instrument chosen at every registry date boundary? Is the outcome right when the same facts are judged on different dates?", "53 / 53 boundaries; 13 / 13 outcome cases", "strong"],
                ["E  Calibration", "Does the generated population match the published tables?", "within 0.94 points (access), 0.57 points (size mix), over size classes with at least 50 rows (thin classes are marked and the harness prints the wider figure too); 87.95% small/marginal vs Census 86.07%", "shows the corpus is realistic"],
                ["F  Reproducibility", "Add a newer instrument at run time; does an old assessment reproduce exactly?", "5 / 5, byte-identical", "strong"]],
               [34, 70, 44, 26], bold_first=True))
    s += Callout("limit", ["<b>B1 is not external validation.</b> The corpus labels come from a second implementation of the same reading of the same circulars by the same person. "
                           "Two implementations agreeing is worth something (it caught defect 12), but it is not proof the reading is right. <b>B2 flatters the fallback</b>: in this corpus the reason "
                           "code is a function of the same features the model sees, so a real lender's code would agree less. The B2 percentages vary a little between machines because the "
                           "risk model is retrained (rebuilt here: 74.9% and 94.6%; the README quotes 74.0% and 94.5%)."])
    s += H2("Eight real reported cases")
    s.append(P("<font name='Mono'>eval/real_cases.py</font> reconstructs eight fact patterns from real reports: a news report, a State government direction or an RBI enforcement action. "
               "<b>Six are addressed and two are not</b>, and both gaps are recorded."))
    s.append(T([["", "Case", "Result"],
                ["R1", "Karnataka: farm loan refused on a credit-bureau score", "Blocked: KA-ADV"],
                ["R2", "Maharashtra: CIBIL used for a crop loan (the State threatened an FIR)", "Blocked: MH-ADV"],
                ["R3", "<b>Tamil Nadu</b>: cooperative societies demanded a CIBIL score (2025 protests)", "<b>Not addressed.</b> Tamil Nadu issued no standing direction like Karnataka's. Inventing one from news reports alone would be the invented-citation error"],
                ["R4", "Tenant farmer refused for want of land records", "Blocked: KCC-MC/4"],
                ["R5", "Share cropper refused; the landowner would not sign", "Blocked: KCC-MC/4"],
                ["R6", "Collateral taken on a ₹1,20,000 crop loan (RBI penalised Union Bank ₹63.6 lakh, May 2025)", "Approval stands, breach recorded: COLL-24"],
                ["R7", "The same collateral demand at ₹1,80,000 in June 2024", "Correctly no breach: the ceiling was ₹1,60,000 then"],
                ["R8", "<b>Cooperative required a no-objection certificate</b> from a nationalised bank", "<b>Not addressed.</b> A documentary barrier is not a <i>reason</i>, so a reason-based auditor cannot see it"]],
               [10, 90, 74], bold_first=True))
    s.append(P("R6 and R7 together are the temporal claim in miniature: identical conduct, opposite verdicts, because the ceiling moved on 1 January 2025."))
    s += H2("The tests")
    s.append(P("<b>718 tests</b> are collected and <b>717 pass</b>; the one that does not run is the classifier's opt-in test. The suite passes on Python 3.11 in about 80 to 105 seconds; at the pre-review audit it passed on 3.10 as well, and for the last change the certificate tests were re-run on 3.10. "
               "(A saved classifier only loads under the scikit-learn version that trained it, so train it with the Python you will test with.) Run with <font name='Mono'>python3 -m pytest</font>. "
               "The tests now come in layers, from examples to exhaustive checks:"))
    s.append(T([["Suite", "Tests", "What it does"],
                ["tests/test_kisancert.py", "281", "The core suite: the 22 golden cases, the date boundaries, 36 injection attempts, 26 malformed-date tests, the certificate and key registry, the API, and one that fails if an API key is ever committed"],
                ["tests/test_reason_classifier.py", "77", "The free-text classifier: never acts below its floor, abstains on the cooperative-NOC phrase, and every existing certificate's hash is unchanged"],
                ["tests/test_boundaries.py", "111", "107 hand-written observations on both sides of every threshold and registry edge, plus <b>33 mutants</b>: copies of the rule base edited the way a careless change would be. Every mutant must change at least one observation, so a boundary that nothing checks is caught"],
                ["tests/test_prolog_exhaustive.py", "4", "SWI-Prolog's own checks, with no Python in the loop: static analysis (<font name='Mono'>check/0</font>), and a plunit grid of <b>537,600</b> combinations of a boundary-value abstraction of the facts, each required to have exactly one controlling clause. Verification by exhaustion over a stated finite abstraction, not a proof about all inputs. About 20 s; <font name='Mono'>KISANCERT_SKIP_EXHAUSTIVE=1</font> skips it"],
                ["tests/test_properties.py", "7", "Hypothesis property tests over the engine and the gate: the gate never worsens an applicant; unlawful denial implies the bank denied; exactly one controlling clause for any facts; a date shift inside one validity window changes nothing; an irrelevant field does not matter; raising debt-to-income never removes a prudential denial. They are randomised, not proofs"],
                ["tests/test_engine_concurrency.py, test_ledger_concurrency.py", "4 + 1", "Many threads and live concurrent requests, run in a child process so a hang cannot freeze the test run. These pin pre-review defects A and C"],
                ["tests/test_verifier_trust.py", "16", "The verifier never takes its key from the certificate; a forgery signed with an outsider's key is UNVERIFIED; pinned keys behave as described (defect B)"],
                ["tests/test_legacy_encoding.py", "13", "A ledger signed before whole-number decimals were folded still verifies, alone or mixed with new records, and tampering with an old record is still caught. Two mutants of the fix (accept anything as old; never recognise old) are each killed"],
                ["tests/test_factual_strings.py, test_claims_wording.py", "8 + 58", "Strings a banker could check against rbi.org.in, and sentences the project no longer allows itself: they ban the overclaims a reviewer could disprove and require the qualifications that replaced them"]],
               [50, 14, 110], bold_first=True))
    s.append(P("The project also sets out to <b>prove the tests have teeth</b>: the property test is run against the original gate bug put back, and the boundary suite against its 33 mutants. "
               "A green suite shows nothing if the suite cannot fail."))
    s += H2("Nineteen defects the project found in itself")
    s.append(P("This is described as the most distinctive thing about the project. Each defect was found by checking the code against the source text, fuzzing it, or running it for real, "
               "and each has a regression test. A selection, in plain words:"))
    s.append(T([["#", "What was wrong", "Why it mattered"],
                ["16", "A date written <font name='Mono'>01/09/2026</font> sorted before every rule, so no law was “in force”", "A tenant farmer refused for no title was <b>left refused</b>, with no error. The most serious defect"],
                ["5", "The gate set the outcome to the lawful outcome unconditionally", "An approval could be turned into a refusal"],
                ["18", "PSL para 9.4(iii)'s qualifier (“whose share of landholding is within the limits”) was dropped", "A share cropper on 20 hectares was classed small"],
                ["12", "The corpus labeller applied Maharashtra's June 2024 direction to refusals dated 2020–21", "Found by giving rows real dates: Prolog and the labeller disagreed on 13 of 1,000"],
                ["13", "Certificate detail was chosen by a hard-coded list of clause ids", "A 2018 certificate quoted a ₹1,60,000 ceiling when it was ₹1,00,000"],
                ["14", "A test authority overwrote the real signing key", "The verifier then called intact records “invalid”, which reads as tampering"],
                ["15", "Facts were built by string-pasting", "An apostrophe in a place name broke the Prolog parser"],
                ["17", "Submitting a non-certificate to /api/verify gave a 500", "“Cannot be checked” is not a server fault"]],
               [10, 82, 82], bold_first=True))
    s.append(P("<b>The pattern:</b> defects 11, 13, 16 and 17 share a cause: a silent fallback where there should have been a refusal. Each produced a confident answer instead of an error. All are now raises."))
    s += H2("Four more, found by the audit before the final review")
    s.append(P("On 14 October 2026 the project was audited before its final review. Each defect below was reproduced by running the code, then fixed with a regression test. "
               "They are lettered, apart from 1 to 19, which the project found in its own development."))
    s.append(T([["", "What was wrong", "Fix"],
                ["A", "<b>The Prolog engine was shared by every thread.</b> Two threads: <font name='Mono'>NestedQueryError</font> on 299 of 300 audits. Four or more: no audit ever returned. (A macOS run saw 25 to 40% wrong controlling clauses.)", "One re-entrant lock around every engine call"],
                ["B", "<b>The verifier trusted the key printed on the certificate.</b> A certificate signed with an outsider's own key was reported <font name='Mono'>ok, intact</font>", "The key comes only from the key registry or one the reader pins. Unknown means UNVERIFIED"],
                ["C", "<b>Concurrent audits collided on the ledger sequence number.</b> 2 of 30 live audits returned HTTP 500", "One lock around read, sign and insert"],
                ["D", "<b>Python 3.11 accepts <font name='Mono'>20260901</font> and <font name='Mono'>2026-W36-2</font> as dates</b>, so the strict-date guard had a hole on newer Pythons", "Exactly <font name='Mono'>YYYY-MM-DD</font>, ASCII digits"]],
               [8, 112, 54], bold_first=True))
    s.append(P("Three facts were corrected at the same time: the PSL-25 direction number (<font name='Mono'>BC.No.13</font>, not <font name='Mono'>BC.No.12</font>), the Ombudsman scheme named in the redressal channel "
               "(the Reserve Bank - Integrated Ombudsman Scheme, 2026), and the German Credit label in the benchmark file (published as 1 = good, 2 = bad; the loader recodes it so that 1 = default). "
               "After these, the console's own two faults (the false “Altered”, and the mislabelled classifier ground) were fixed upstream in commit 25d61e2. Part 3 lists what remains open."))
    return s
