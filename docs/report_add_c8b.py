
H("8.4  Reflection on the Engineering Process")
P("Three lessons came out of this work that generalise beyond the particular "
  "problem, and they are recorded here because they changed how the project "
  "was conducted rather than merely what it produced.", indent=True)
P("The first is that a silent fallback is the characteristic failure of a "
  "rule-based system. Four of the twenty-five defects shared that shape, and "
  "all four were invisible to the test suite as it stood when they were "
  "introduced. A fallback is attractive because it keeps the system "
  "responding; it is dangerous because it keeps the system responding with an "
  "answer nobody asked it to guess. Defect 16 is the clearest case: an Indian "
  "date format selected no law at all, produced no error, and left a protected "
  "farmer refused. The design rule that emerged is that where a derivation "
  "cannot establish an answer it must say so rather than supply one.",
  indent=True)
P("The second is that comparing an encoding against its source is worth more "
  "per hour than any other single activity. Ten of the twenty-five defects "
  "came from re-reading the circulars against the code, and two more from the "
  "formal word-by-word check. Both of the latter changed an outcome for a real "
  "category of farmer: one would have classified a share cropper farming "
  "twenty hectares as small or marginal, and the other narrowed a subvention "
  "sub-limit the circular leaves open. No test the project could have written "
  "would have caught either, because the tests and the rules encoded the same "
  "misreading.", indent=True)
P("The third is that an evaluation harness is itself a subject for testing. "
  "Defect 12 was found when real decision dates were given to the corpus: the "
  "labeller was applying a state direction of June 2024 to refusals dated 2020 "
  "and 2021, because the advisory carried no validity window on the labelling "
  "side. The harness caught a bug in its own labelling, which is the strongest "
  "argument available for building the evaluation before trusting any figure "
  "it produces.", indent=True)

H("8.5  Assessment Against the Objectives")
P("Table 8.2 returns to the seven objectives of Section 1.2 and records the "
  "evidence for each. All seven are met on the criteria stated at the outset. "
  "The table deliberately repeats the criterion rather than paraphrasing it, "
  "so that a reader can check the claim against what was promised rather than "
  "against what was convenient to deliver.", indent=True)
TABLE(ch, "The Seven Objectives Against the Evidence Produced", [
 ["No.", "Criterion stated at the outset", "Evidence", "Met"],
 ["O1", "At least ten instruments; every provision checked against the "
  "published circular", "14 instruments; 23 of 25 verbatim, two defects found "
  "and fixed", "Yes"],
 ["O2", "Correct governing provision at every registry date boundary",
  "53 of 53 boundaries; 13 of 13 outcome-by-date cases", "Yes"],
 ["O3", "Clause binding accuracy on the deployment path",
  "100 per cent over n = 1000; every clause resolves to a named instrument",
  "Yes"],
 ["O4", "Gate effectiveness and approval preservation over the whole corpus",
  "56 of 56 protections fired; 665 of 665 approvals untouched", "Yes"],
 ["O5", "Tamper detection across mutated fields; offline verification",
  "100 of 100 detected, for edits made without the key; verification needs a certificate and a 32-byte key",
  "Yes"],
 ["O6", "Corpus marginals reproduce published figures within a stated "
  "tolerance", "Largest deviation 0.94 points; independent census check at "
  "87.95 against 86.07 per cent", "Yes"],
 ["O7", "Certificate payload byte-identical on re-run after registry extension",
  "5 of 5 byte-identical", "Yes"],
], [0.45, 1.9, 2.1, 0.5])
P("Meeting a criterion is not the same as the system being correct, and the "
  "distinction matters. Objective O3 is met at 100 per cent, but Section 7.4.1 "
  "explains that the figure measures two implementations of one reading "
  "agreeing with each other. The criterion was well chosen for what it can "
  "establish and poorly chosen as a proxy for correctness, which is why "
  "objective O1 carries a provenance check and why the twenty-two independent "
  "golden cases exist at all.", indent=True)
