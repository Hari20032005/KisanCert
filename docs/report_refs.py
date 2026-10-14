# ############################ REFERENCES ####################################
refs_head = P("REFERENCES", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, caps=True,
              space_after=18)
refs_head.paragraph_format.page_break_before = True
BM(refs_head, "tocrefs")

REFS = [
 "Barocas, S., & Selbst, A. D. (2016). Big data's disparate impact. "
 "California Law Review, 104(3), 671–732.",

 "Bench-Capon, T., Araszkiewicz, M., Ashley, K., Atkinson, K., Bex, F., "
 "Borges, F., ... & Wyner, A. (2012). A history of AI and law in 50 papers: "
 "25 years of the International Conference on AI and Law. Artificial "
 "Intelligence and Law, 20(3), 215–319.",

 "Besold, T. R., d'Avila Garcez, A., Bader, S., Bowman, H., Domingos, P., "
 "Hitzler, P., ... & Zaverucha, G. (2017). Neural-symbolic learning and "
 "reasoning: A survey and interpretation. arXiv preprint arXiv:1711.03902.",

 "Burrell, J. (2016). How the machine 'thinks': Understanding opacity in "
 "machine learning algorithms. Big Data & Society, 3(1), 1–12.",

 "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. "
 "In Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge "
 "Discovery and Data Mining (pp. 785–794). ACM.",

 "d'Avila Garcez, A., & Lamb, L. C. (2023). Neurosymbolic AI: The 3rd wave. "
 "Artificial Intelligence Review, 56(11), 12387–12406.",

 "Doshi-Velez, F., & Kim, B. (2017). Towards a rigorous science of "
 "interpretable machine learning. arXiv preprint arXiv:1702.08608.",

 "Goodman, B., & Flaxman, S. (2017). European Union regulations on algorithmic "
 "decision-making and a 'right to explanation'. AI Magazine, 38(3), 50–57.",

 "Governatori, G., & Rotolo, A. (2010). A conceptually rich model of business "
 "process compliance. In Proceedings of the 7th Asia-Pacific Conference on "
 "Conceptual Modelling (pp. 3–12). Australian Computer Society.",

 "Hashmi, M., Governatori, G., Lam, H.-P., & Wynn, M. T. (2018). Are we done "
 "with business process compliance: State of the art and challenges ahead. "
 "Knowledge and Information Systems, 57(1), 79–133.",

 "Hoekstra, R., Breuker, J., Di Bello, M., & Boer, A. (2007). The LKIF core "
 "ontology of basic legal concepts. In Proceedings of the Workshop on Legal "
 "Ontologies and Artificial Intelligence Techniques (pp. 43–63).",

 "Hofmann, H. (1994). Statlog (German credit data) [Data set]. UCI Machine "
 "Learning Repository. https://doi.org/10.24432/C5NC77",

 "Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting "
 "model predictions. In Advances in Neural Information Processing Systems 30 "
 "(pp. 4765–4774).",

 "Ministry of Agriculture and Farmers Welfare. (2019). Agriculture Census "
 "2015-16: All India report on number and area of operational holdings. "
 "Government of India.",

 "National Statistical Office. (2021). Situation assessment of agricultural "
 "households and land and livestock holdings of households in rural India, "
 "2019 (NSS 77th round, Report No. 587). Ministry of Statistics and Programme "
 "Implementation, Government of India.",

 "Palmirani, M., & Vitali, F. (2011). Akoma-Ntoso for legal documents. In G. "
 "Sartor, M. Palmirani, E. Francesconi, & M. A. Biasiotti (Eds.), Legislative "
 "XML for the semantic web (pp. 75–100). Springer.",

 "Reserve Bank of India. (2018). Master circular — Kisan Credit Card "
 "(KCC) Scheme (RBI/2018-19/10, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19).",

 "Reserve Bank of India. (2019). Report of the Internal Working Group to "
 "Review Agricultural Credit. Mumbai: Reserve Bank of India.",

 "Reserve Bank of India. (2020). Master directions — Priority sector "
 "lending (PSL) targets and classification "
 "(FIDD.CO.Plan.BC.5/04.09.01/2020-21).",

 "Reserve Bank of India. (2024). Credit flow to agriculture — Collateral "
 "free agricultural loans (RBI/2024-2025/96, "
 "FIDD.CO.FSD.BC.No.10/05.05.010/2024-25).",

 "Ribeiro, M. T., Singh, S., & Guestrin, C. (2016). “Why should I trust "
 "you?”: Explaining the predictions of any classifier. In Proceedings of "
 "the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data "
 "Mining (pp. 1135–1144). ACM.",

 "Rudin, C. (2019). Stop explaining black box machine learning models for high "
 "stakes decisions and use interpretable models instead. Nature Machine "
 "Intelligence, 1(5), 206–215.",

 "Sergot, M. J., Sadri, F., Kowalski, R. A., Kriwaczek, F., Hammond, P., & "
 "Cory, H. T. (1986). The British Nationality Act as a logic program. "
 "Communications of the ACM, 29(5), 370–386.",

 "Wachter, S., Mittelstadt, B., & Russell, C. (2018). Counterfactual "
 "explanations without opening the black box: Automated decisions and the "
 "GDPR. Harvard Journal of Law & Technology, 31(2), 841–887.",
]
for r in REFS:
    P(r, left=0.0, hanging=0.5, space_after=8, line=1.5)

# ============================== APPENDIX A ==================================
appx_sec = d.add_section(WD_SECTION.NEW_PAGE)
appx_sec.page_width, appx_sec.page_height = Inches(8.27), Inches(11.69)
appx_sec.left_margin, appx_sec.right_margin = Inches(1.5), Inches(1.0)
appx_sec.top_margin = appx_sec.bottom_margin = Inches(1.0)
appx_sec.footer.is_linked_to_previous = False          # an empty footer: no page number
BM(P("APPENDIX A", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, caps=True,
     space_after=16), "tocappx")

H("A.1  Running the System", before=0)
P("The project requires Python 3.10 or later and SWI-Prolog. The following "
  "sequence builds the corpus, trains the stand-in model and starts the "
  "service. The API tests need httpx older than 0.28, which requirements.txt "
  "pins; a newer one fails them for a reason unrelated to this system.")
CODE([
 "pip install -r requirements.txt",
 "python3 -m src.data.fetch_real    # PDFs; hashes in SOURCES.md",
 "python3 -m src.data.extract_real  # nine tables from the PDFs",
 "./demo.sh setup                   # corpus and models a clone lacks",
 "./demo.sh check                   # 717 passed, 1 opt-in skipped",
 "python3 -m eval.evaluate          # the six tracks in full",
 "./demo.sh serve                   # API and interfaces, port 8077",
])

H("A.2  Sample Certificate Payload")
P("The payload below is an extract of the signed content of a certificate "
  "issued for the flagship case in Section 6.2. The signature covers the whole "
  "payload together with the previous record's hash.")
CODE([
 "{",
 "  \"final_decision\": \"mandatory_review\",",
 "  \"bank_decision\": \"deny\",",
 "  \"decision_source\": \"lender_supplied\",",
 "  \"controlling_clause\": \"KCC-MC/4\",",
 "  \"citation\": \"Master Circular - Kisan Credit Card (KCC) Scheme,",
 "                RBI/2018-19/10, FIDD.CO.FSD.BC.No.6/05.05.010/2018-19\",",
 "  \"citation_date\": \"2018-07-04\",",
 "  \"authority_weight\": \"binding\",",
 "  \"ground\": \"landholding\",",
 "  \"ground_source\": \"recorded_reason_code\",",
 "  \"ground_inferred\": false,",
 "  \"law_as_at\": \"2026-09-01\",",
 "  \"gated\": true,",
 "  \"redressal_channel\": \"RBI Ombudsman under the Reserve Bank -",
 "      Integrated Ombudsman Scheme, 2026 (cms.rbi.org.in);",
 "      District Level Consultative Committee\"",
 "}",
], size=8.5)

H("A.3  Entitlement Derivation in the Rule Base")
P("The following extract shows how priority-sector entitlement and the "
  "collateral-free status are derived. Neither rule names a circular; both "
  "resolve through the registry.")
CODE([
 "psl_entitled(F) :-",
 "    kcc_eligible(F),",
 "    activity(F, A), psl_agriculture_activity(A).",
 "",
 "collateral_free(F) :-",
 "    kcc_eligible(F),",
 "    decision_date(F, D),",
 "    loan_amount(F, Amt),",
 "    collateral_free_ceiling(D, Ceil),",
 "    Amt =< Ceil.",
 "",
 "% Scheme eligibility does not depend on landholding: KCC-MC para 4",
 "% names tenant farmers, oral lessees and share croppers.",
 "kcc_eligible(F) :-",
 "    occupation(F, farmer),",
 "    farmer_category(F, C), kcc_covered_category(C).",
])

H("A.4  Repository Layout")
TABLE("A", "Principal Directories of the Repository", [
 ["Path", "Contents"],
 ["src/rules/", "kcc_psl.pl, the rule base and instrument registry; engine.py, "
  "the pyswip bridge"],
 ["src/gate/", "gating.py, the one-directional gate"],
 ["src/cert/", "certificate.py and verify.py, the ledger and three-state "
  "verifier"],
 ["src/model/", "train.py, the stand-in risk model; reason_classifier.py"],
 ["src/data/", "fetch_real.py, extract_real.py, real_sources.py, augment.py"],
 ["src/api/", "main.py, security.py, explanations.py and the two interfaces"],
 ["eval/", "evaluate.py (six tracks), golden_cases.py, real_cases.py"],
 ["tests/", "718 collected cases across fourteen modules"],
 ["data/real/", "The nine tables extracted from the published PDFs"],
 ["docs/", "Provenance, evaluation and review documents"],
], [1.35, 4.25])
