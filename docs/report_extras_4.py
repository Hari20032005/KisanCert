
H("4.4  Distribution of Effort")
P("Table 4.4 records where the effort actually went, which differs "
  "instructively from where it was planned to go. The symbolic core was "
  "cheaper than expected and the hardening phases dearer. The free-text "
  "classifier consumed a full phase and produced a negative result, which is "
  "reported in Section 7.2.1 rather than quietly dropped.", indent=True)
TABLE(ch, "Distribution of Effort Across the Work", [
 ["Area", "Planned", "Actual", "Comment"],
 ["Symbolic rule base and registry", "30 per cent", "22 per cent",
  "Declarative rules were quicker to write than expected; the expensive part "
  "was verifying them against the circulars"],
 ["Evaluation harness", "15 per cent", "20 per cent",
  "Grew from two tracks to six as each new question needed its own evidence"],
 ["Certificates and verification", "15 per cent", "13 per cent",
  "Largely as planned"],
 ["Data ingestion and calibration", "10 per cent", "15 per cent",
  "Parsing published PDFs reliably was harder than anticipated"],
 ["Interfaces", "15 per cent", "10 per cent", "Server-rendered pages kept this "
  "small"],
 ["Hardening and audit", "10 per cent", "15 per cent",
  "Six further defects surfaced, including two concurrency faults"],
 ["Free-text classifier", "5 per cent", "5 per cent",
  "Completed; the result was negative and is reported as such"],
], [1.75, 0.95, 0.95, 2.0])

H("4.5  Tools and Development Environment")
P("The work was carried out on a standard workstation with no specialised "
  "hardware. Table 4.5 lists the environment, which matters because "
  "reproducibility was a stated objective and a reader should be able to "
  "rebuild every figure.", indent=True)
TABLE(ch, "Development Environment", [
 ["Component", "Version and purpose"],
 ["Python", "3.10; application, evaluation and tests"],
 ["SWI-Prolog", "10.0.2; the rule base, accessed through pyswip"],
 ["XGBoost", "2.x; the stand-in risk model"],
 ["scikit-learn", "1.5; the free-text classifier and the benchmark split"],
 ["FastAPI and uvicorn", "The service and its ten endpoints"],
 ["cryptography", "Ed25519 signing and verification"],
 ["SQLite", "The append-only certificate ledger and the audit log"],
 ["poppler", "Extraction of the published survey and census tables"],
 ["pytest", "718 collected test cases across fourteen modules"],
 ["Git", "Version control; every defect fix carries its regression test in the "
  "same commit"],
], [1.5, 4.1])
