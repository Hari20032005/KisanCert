# ML Evaluation Methodology: Reviewer Attack Surface and Fixes for KisanCert

Scope: the risk model (XGBoost stand-in, German Credit benchmark, SHAP-argmax fallback) and the free-text refusal-reason classifier. Current as of 13 Oct 2026.

How to read the evidence labels. "Cited" = from a source I opened this session (link given). "Own measurement" = I ran the project's own code in this repository (scripts saved in `ml_evaluation_scripts/` next to this file; each prints the numbers quoted here; sklearn 1.5.2, xgboost 3.2.0, numpy 1.26.4). "Inference" = my reasoning, not a sourced fact. Own measurements are not peer-reviewed; they use the author's data and configuration and can be rerun in minutes. Where a number differs from what the author reports, I say so.

Layout: one section per key question (Takeaway / Cited Findings / Inferences / Gaps), then four deliverable sections requested by the coordinator: prioritised weaknesses with fixes and effort, exact safer wording, key citations, five hostile reviewer questions.

---

## 1. UCI German Credit as a benchmark: what AUC to expect, how uncertain is 0.82, what is wrong with the dataset

### Takeaway
0.82 on one 250-row split is plausible but a favourable draw: repeated-split and repeated-CV AUC for the same configuration is about 0.79 (SD about 0.025 across random splits), which sits inside the published 0.75-0.81 band, and the single-split 95% CI is roughly [0.77, 0.88]. The dataset itself is a 1973-75 regional-bank sample with oversampled bad loans, accepted applicants only, and a documented wrong code table, so it supports "the pipeline works on real credit outcomes", not anything about Indian farm credit.

### Cited Findings
- Lessmann et al. (2015, EJOR 247(1):124-136) benchmark classifiers on seven credit data sets including German credit (GC: 1,000 cases, 20 variables, bad rate .300) using 10x2-fold cross-validation, explicitly "to avoid bias due to a lucky sample" — [Lessmann et al. 2015 PDF](https://crc.business-school.ed.ac.uk/sites/crc/files/2023-10/Benchmarking-State-of-the-Art-Classification-Algorithms-for-Credit-Scoring-Lessmann-Seow-Baesens-and-Thomas.pdf), DOI [10.1016/j.ejor.2015.05.030](https://doi.org/10.1016/j.ejor.2015.05.030)
- Lessmann Table 5, GC column, AUC (standard deviation across folds in brackets): LR .784 (.012), Random Forest .789 (.013), Bagging .788 (.014), AdaBoost-type "Boost" .772 (.012), stochastic gradient boosting "SGB" .751 (.015), ANN .791 (.014), SVM-RBF .799 (.011), BagNN .802 (.010), CART .706 (.031) — [Lessmann et al. 2015 PDF](https://crc.business-school.ed.ac.uk/sites/crc/files/2023-10/Benchmarking-State-of-the-Art-Classification-Algorithms-for-Credit-Scoring-Lessmann-Seow-Baesens-and-Thomas.pdf)
- Lessmann Table 6 (heterogeneous ensembles) on GC: simple average, weighted average, EPVRL and GASEN all .807 (.008); best single base model (BBM) .795; Stacking .734 — the highest mean AUC reported for GC in that study is about .81 — [Lessmann et al. 2015 PDF](https://crc.business-school.ed.ac.uk/sites/crc/files/2023-10/Benchmarking-State-of-the-Art-Classification-Algorithms-for-Credit-Scoring-Lessmann-Seow-Baesens-and-Thomas.pdf)
- Gunnarsson et al. (2021, EJOR 295:292-305) evaluate on ten retail credit sets including GC (n=1,000, bad rate .300) with Nx2 cross-validation (N=10 for small sets), report XGBoost as the best classifier overall (best AUC on five of ten sets), and find deep networks do not beat shallower ones; per-dataset AUC values are only in a figure, so I do not quote a German-credit XGBoost number from it — [Gunnarsson et al. 2021 preprint](https://lirias.kuleuven.be/retrieve/612680)
- OpenML task 31 (credit-g, 10-fold CV): the highest-AUC runs on the listing I pulled are random-forest variants at 0.8068, 0.8061, 0.8054, 0.8054, 0.8048 (uploaded 2017); the listing had only 14 runs and none was XGBoost — [OpenML evaluation API, task 31](https://www.openml.org/api/v1/json/evaluation/list/function/area_under_roc_curve/task/31/limit/15/sort_order/desc)
- UCI page: 1,000 instances, 20 attributes, donated 16 Nov 1994 by Hans Hofmann, DOI 10.24432/C5NC77, licence CC BY 4.0; label coding 1 = Good, 2 = Bad; cost matrix 5 for classing a bad customer as good, 1 for the reverse; attribute 9 "personal status and sex" (A91-A95 mixes sex and marital status); attribute 20 "foreign worker"; a second numeric file was edited by Strathclyde University with added indicator variables; the page's "Baseline Model Performance" section is empty — [UCI Statlog German Credit](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data)
- Grömping (2019): the data are a stratified sample of 1,000 credits (300 bad, 700 good) from 1973 to 1975 from a large regional bank in southern Germany; bad credits are heavily oversampled and the sources put the actual prevalence of bad credits at around 5% — [Grömping 2019, Report 4/2019](http://www1.beuth-hochschule.de/FB_II/reports/Report-2019-004.pdf)
- Grömping: all debtors had already passed creditworthiness checks, "a severe limitation for the usability of the data in support of credit decisions for general requests" (accepted applicants only, i.e. selection bias) — [Grömping 2019](http://www1.beuth-hochschule.de/FB_II/reports/Report-2019-004.pdf)
- Grömping: the Statlog code table is wrong; the coding for `people_liable` (A18) and `foreign_worker` (A20) must be switched (read literally, more than 90% of debtors are foreign workers); the combined sex/status variable puts single males and non-single females in one category so sex cannot be recovered; the data are "very old (1973 to 1975)" — [Grömping 2019](http://www1.beuth-hochschule.de/FB_II/reports/Report-2019-004.pdf)
- A corrected release, "South German Credit", is at UCI (DOI 10.24432/C5QG88, CC BY 4.0, 700 good / 300 bad, 20 predictors); its page says sex cannot be fully recovered from `personal_status_sex` — [UCI South German Credit](https://archive.ics.uci.edu/dataset/573)
- German Credit is one of the three most used fairness datasets (with Adult and COMPAS), and Fabris et al. question whether these are suitable general-purpose fairness benchmarks — [Fabris et al. 2022, DMKD](https://arxiv.org/abs/2202.01711)
- Hanley and McNeil (1982) give closed-form approximate standard errors for a single AUC; DeLong, DeLong and Clarke-Pearson (1988, Biometrics 44(3):837-845) give the nonparametric U-statistic variance and the standard test for correlated AUCs — [Hanley and McNeil 1982 PDF](https://math.ucdavis.edu/~saito/data/roc/hanley-mcneil-auc.pdf); [DeLong et al. 1988 record](https://scholars.duke.edu/publication/712661)

### Own measurements (project code, `src/model/train.py` `XGB_PARAMS`, `load_german_credit`; script `ml_evaluation_scripts/german_ci.py`)
- Reproduced exactly: seed-42 stratified 75/25 split, AUC 0.8219, accuracy 0.812. Test set 250 rows, 75 positive (30.0%). Majority-class accuracy is 0.700.
- Single-split 95% CI for the 0.8219: DeLong [0.766, 0.878] (SE 0.0287, width 0.113); bootstrap percentile B=5000 [0.763, 0.875] (width 0.112); Hanley-McNeil [0.760, 0.884] (SE 0.032). For n=250 with 75 positives, Hanley-McNeil gives roughly +/-0.063 at AUC 0.82 and +/-0.065 at 0.80. Rule of thumb: SE about 0.03, 95% half-width about 0.06.
- 300 random stratified 75/25 splits, same configuration: mean AUC 0.7866, SD 0.0254, 2.5-97.5 percentile [0.738, 0.836], min 0.715, max 0.853; mean accuracy 0.764. Seed 42 sits at the 92nd percentile (7.7% of splits score at least 0.8219).
- 5x10 repeated stratified 5-fold CV (50 folds): XGBoost mean AUC 0.7894 (SD across folds 0.033); logistic regression (one-hot + scaled numerics, C=1) 0.7868 (SD 0.031). On the seed-42 split LR scores 0.8043 (accuracy 0.772). XGBoost has no measurable edge over LR on this data.
- Dropping `personal_status_sex` and `foreign_worker`: 5x10 CV AUC 0.7914 versus 0.7894 with them (no loss); seed-42 split 0.8096 versus 0.8219.
- Code reading: `models/german_credit_benchmark.json` says `"label": "1 = bad credit (default), as published"`, but the published coding is 1 = Good, 2 = Bad; the loader recodes to 1 = bad, so the note misdescribes the published file. Categorical columns are encoded with `astype("category").cat.codes` (alphabetical code order, e.g. A41 sorts before A410), an arbitrary ordinal for trees; effect not tested.

### Inferences
- 0.82 is not evidence of leakage: the fit uses only the training rows and the codes are not target-derived. It is a good draw (92nd percentile). A reviewer can reproduce the lower number in two minutes, so lead with the repeated-CV figure.
- The honest headline is "about 0.79 (95% interval of a single 250-row split about 0.74-0.84), same as logistic regression, within the 0.75-0.81 published band". That still supports "the configuration is not broken". It does not support "the configuration is well chosen", because a plain LR matches it.
- AUC is largely insensitive to the 30% vs 5% prior shift if class-conditional score distributions are unchanged (standard ROC property, Fawcett 2006; I could not retrieve the passage to verify its wording). Accuracy, and the 0.812, are not: they depend on the 30% sample prior and a 0.5 threshold, and the dataset's own 5:1 cost matrix implies a threshold near p(bad)=1/6, not 0.5. Drop accuracy from the headline or report it beside the 0.70 majority baseline.
- Selection bias (accepted applicants only) and oversampling mean the German data cannot say how a model performs on the applicants a lender refuses, which is exactly the population KisanCert audits.

### Gaps
- No peer-reviewed German-credit AUC table for XGBoost specifically was retrieved; Lessmann's study predates XGBoost (its boosting variants are AdaBoost-type and stochastic gradient boosting), and Gunnarsson's per-dataset numbers are only in a figure.
- Effect of ordinal vs one-hot vs native categorical encoding on the German AUC was not tested.
- I did not test the South German Credit file (UCI 573) in place of Statlog.

---

## 2. Is "external benchmark on an unrelated population" a valid way to validate a configuration? What stronger alternatives exist?

### Takeaway
It is a recognised way to sanity-check a learning pipeline (the credit-scoring literature benchmarks algorithms across several public sets), but a weak and single-dataset argument for "the configuration is sound", and not validation for the target population. Stronger and cheap: several public credit sets with repeated CV and a baseline, a ceiling analysis of the synthetic labels, and a sensitivity analysis. No public loan-level Indian farm-credit repayment data was found.

### Cited Findings
- The credit-scoring benchmark literature ranks classifiers across several data sets, and the order differs by set: on GC the SVM-RBF (.799) beats RF (.789) and AdaBoost (.772), while on AC LR and RF tie at .931; Lessmann ranks by average rank over seven sets, not by one — [Lessmann et al. 2015 PDF](https://crc.business-school.ed.ac.uk/sites/crc/files/2023-10/Benchmarking-State-of-the-Art-Classification-Algorithms-for-Credit-Scoring-Lessmann-Seow-Baesens-and-Thomas.pdf)
- Gunnarsson et al. use ten sets (AC, GC, Th02, Bene1-3, HMEQ, UK, TC, GMC); the sets named as UCI-hosted are German, Australian and Taiwan credit — [Gunnarsson et al. 2021 preprint](https://lirias.kuleuven.be/retrieve/612680)
- The Fed's SR 11-7 model-risk guidance was superseded by SR 26-2 on 17 April 2026; the Fed letter describes SR 26-2 as risk-based and "most relevant to banking organizations with over $30 billion in total assets" — [Federal Reserve SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm). Secondary summaries of SR 11-7 describe validation as conceptual soundness, outcomes analysis (predictions against actual outcomes) and benchmarking (comparison with alternatives); I did not open the SR 11-7 text or the SR 26-2 attachment, so treat that three-way split as secondhand — [SR 11-7 letter page](https://www.federalreserve.gov/supervisionreg/srletters/sr1107.htm)
- Public Indian household data with credit content exists but I found no public repayment/default flag: the NSS 48th-round (1992) debt and investment survey has loan-level files including loans written off — [microdata.gov.in catalogue 70](https://microdata.gov.in/NADA/index.php/catalog/70/study-description); NABARD NAFIS 2016-17 is available mainly in aggregated form — [NAFIS entry](https://ckandev.indiadataportal.com/dataset/37e176c0-1f82-4839-834a-9b1b22784bfb); ICRISAT VDSA household panel access is via login — [VDSA](https://vdsa.icrisat.org/vdsa-vls.aspx); IHDS-II (ICPSR 36151) shows household/individual/village files with no obvious loan file — [IHDS-II](https://www.icpsr.umich.edu/web/DSDR/studies/36151)
- The project's own generator docstring states that no public data set records an Indian lender's agricultural credit decision with its adverse-action reason code — `src/data/augment.py` (module docstring)
- The NSS 77th-round survey covered 58,035 households in January-August 2019 (visit 1), per a secondary summary; the repo's `data/real/SOURCES.md` gives the same figure with NSO Report No. 587 — [Rural India Online summary](https://wagtail.ruralindiaonline.org/en/library/resource/situation-assessment-of-agricultural-households-and-land-and-livestock-holdings-of-households-in-rural-india)

### Own measurements (script `ml_evaluation_scripts/shap_baseline.py`)
- The synthetic repayment label is `repay_default_risk ~ Bernoulli(sigmoid(-1.1 + 1.6*prior_default + 2.0*max(0, DTI-0.6) + 1.4*(600-credit_score)/300 - 0.35*log1p(hectares)))` (`src/data/augment.py`, `_default_label`). Scoring the corpus with that true logit gives the Bayes-optimal AUC: 0.684 (base rate 0.208). The XGBoost stand-in gets 0.639 +/- 0.019 over 20 random 75/25 splits (author reports 0.65). The in-domain AUC is therefore near its ceiling: it is capped by label noise in the generator, not by the model.

### Inferences
- Correct framing: the German Credit run is a "pipeline sanity benchmark" (does the code, with these hyper-parameters, rank real borrowers about as well as standard methods do?). Benchmarking is not outcomes analysis; there is none for India.
- Strengthen it in about a day: run the same configuration plus an LR baseline with repeated CV on German (1k), Taiwan default (30k) and Give-Me-Some-Credit (150k), using the CIs above. Larger sets give far narrower intervals (SE scales roughly with 1/sqrt(n_positive)). Report all three; do not pick the best.
- The cleanest argument is that the audit's claims do not depend on the stand-in's predictive accuracy: the stand-in is the system under audit. That argument should be made explicitly and the AUC demoted to a plumbing check (see section 6).
- The 1992 NSS loan-level file is too old to calibrate a 2026 lender model, but it is the only public loan-level source found; it could illustrate "loan transactions with written-off flag" structure, not validate anything.

### Gaps
- I did not verify any NAFIS or VDSA microdata release terms or whether either holds loan-level repayment fields.
- I did not search RBI DBIE/Basic Statistical Returns or credit-bureau aggregates for default rates by farm segment.
- I did not retrieve the SR 26-2 attachment or RBI model-risk guidance; an RBI-specific model-validation citation (FREE-AI report, 13 Aug 2025, 26 recommendations per a [KPMG summary](https://kpmg.com/in/en/insights/2025/08/rbi-free-ai-committee-report-on-framework-for-responsible-and-ethical-enablement-of-artificial-intelligence.html)) is unverified against the primary text.

---

## 3. Selective classification and the confidence floor: principled alternatives to a hand-chosen 0.99

### Takeaway
0.99 is an empirical operating point, not a calibrated probability, and in the leave-one-group-out view it is pinned by very few rows. Replace the single number with a risk-coverage curve plus an exact (Clopper-Pearson / Learn-then-Test) bound on the unsafe-action rate; conformal prediction gives set coverage, not control of unsafe actions, so it is the wrong tool unless used through risk control. Post-hoc Platt/isotonic calibration does not help at n=270.

### Cited Findings
- Chow (1970), "On optimum recognition error and reject tradeoff", IEEE Trans. Inf. Theory 16(1):41-46: the foundational optimum rejection rule and the error/reject trade-off — [DBLP record](https://dblp.org/pid/85/786)
- Geifman and El-Yaniv (NeurIPS 2017) build a selective classifier on a trained network that, for a user-set risk level, abstains as needed so error stays at that level with high probability (e.g. 2% top-5 error with 99.9% probability while answering almost 60% of ImageNet test inputs) — [Geifman and El-Yaniv 2017](https://arxiv.org/abs/1705.08500)
- Hendrickx et al., "Machine Learning with a Reject Option: A survey" (arXiv 2021, v3 Feb 2024): covers types of rejection, how to evaluate it, architectures and learning methods — [Hendrickx et al.](https://arxiv.org/abs/2107.11277)
- Learn then Test (Angelopoulos, Bates, Candes, Jordan, Lei): calibrates an existing model's thresholds to meet finite-sample risk-control guarantees by casting calibration as multiple hypothesis testing — [Learn then Test](https://arxiv.org/abs/2110.01052)
- Conformal Risk Control (Angelopoulos, Bates, Fisch, Lei, Schuster) extends conformal prediction to control the expected value of any monotone loss — [Conformal Risk Control](https://arxiv.org/abs/2208.02814)
- Conformal prediction wraps any pre-trained model and yields sets with a user-specified coverage probability under exchangeability; the Angelopoulos-Bates tutorial also covers abstention and distribution shift — [Gentle introduction](https://arxiv.org/abs/2107.07511)
- MAPIE `SplitConformalClassifier`: supports LAC, APS, Top-K and RAPS scores; guarantee is marginal coverage P(Y in C(X)) >= 1 - alpha, not conditional coverage; LAC can return empty sets; default confidence 0.9; API names differ across versions (v1 vs `mapie_v1`) — [MAPIE API](https://mapie.readthedocs.io/en/stable/generated/mapie.classification.SplitConformalClassifier.html); [MAPIE classification theory](https://mapie.readthedocs.io/en/latest/content/conformal-prediction/classification/)
- scikit-learn: `LogisticRegression` "is more likely to return well calibrated predictions by itself" because of the log-loss canonical link, depending on being well specified and on C being "neither too strong nor too low"; sigmoid is "most effective for small sample sizes"; isotonic "will perform as well as or better than sigmoid when there is enough data (greater than ~ 1000 samples)"; isotonic can introduce ties; temperature scaling is the single-parameter multiclass option; the page does not discuss `class_weight` — [scikit-learn calibration guide](https://scikit-learn.org/stable/modules/calibration.html)
- Guo et al. (ICML 2017) define the ECE-style evaluation of confidence and show temperature scaling, a single-parameter variant of Platt scaling, is surprisingly effective — [Guo et al.](https://arxiv.org/abs/1706.04599)
- Kumar, Liang and Ma (NeurIPS 2019) say they estimate calibration error "more accurately than the commonly used plugin estimators" (binned ECE is a plug-in estimator; the abstract does not state the direction of its error) — [Verified Uncertainty Calibration](https://arxiv.org/abs/1909.10155)

### Own measurements (leave-one-group-out, 53 groups, n=270 `train_eval` rows, repo pipeline; scripts `reason_cal.py`, `risk_coverage_ltt.py`)
- Calibration of top-class probability, C=100: balanced weights ECE (10 bins) 0.072, log-loss 0.398, Brier 0.245, mean confidence 0.854, accuracy 0.833; no class weights ECE 0.048, log-loss 0.411, Brier 0.253. At n=270 a 0.02 ECE difference is within noise, so "balanced" is not shown to be harmful or helpful. C=1 is strongly under-confident (ECE 0.249, mean confidence 0.578 versus accuracy 0.826).
- Reliability by confidence bin (balanced, C=100), mean confidence to observed accuracy: [0.5,0.7) n=44, 0.62 to 0.68; [0.7,0.9) n=77, 0.80 to 0.66 (over-confident by 14 points); [0.9,0.95) n=37, 0.93 to 0.95; [0.95,0.99) n=68, 0.97 to 0.97; [0.99,1] n=39, 0.996 to 1.00. High-confidence region is reliable; the middle is not.
- Nested post-hoc calibration (inner GroupKFold within each outer leave-one-group-out fold): isotonic ECE 0.027 but log-loss 0.463 (worse than 0.398); sigmoid ECE 0.093, log-loss 0.446. Neither is an improvement on proper scoring rules.
- Risk-coverage (unsafe = actionable ground proposed that differs from the true label, including a true `other` acted on): floor 0.50: 153 acts, 23 unsafe; 0.80: 116 acts, 7 unsafe; 0.90: 90 acts, 1 unsafe (selective risk 1.1%), 89 of 154 actionable rows correctly named (57.8%); 0.95: 69 acts, 1 unsafe; 0.97: 56 acts, 0 unsafe, 36.4% of actionable rows; 0.98: 45 acts, 0 unsafe; 0.99: 32 acts, 0 unsafe, 20.8% of actionable rows. The reported "acts on 1 in 17" for the 35 verified external rows is consistent (1 act at 0.99, 0 unsafe).
- Exact one-sided 95% (Clopper-Pearson) upper bounds for zero observed unsafe decisions: 0 of 270 rows 1.1%; 0 of the 116 `other` rows 2.5% (author's file reports 2.6%); 0 of 32 acts 8.9%; 0 of 3 external acts 63%; treating the 53 groups as the independent units, 0 of 53 gives 5.5%.
- Learn-then-Test, fixed-sequence (walk the floor downward, keep lowering while the Clopper-Pearson upper bound on P(unsafe action per row) stays under alpha at delta=0.05): alpha=0.02 selects floor 0.895 (58.4% of actionable rows covered, 91 acts); alpha=0.03 selects 0.88; alpha=0.05 selects 0.78 (71.4%); alpha=0.01 cannot be certified with n=270.
- Split-conformal (LAC score) with the calibration quantile computed from other groups' out-of-fold scores: empirical set coverage tracks nominal (0.904 at alpha=0.10; 0.952 at 0.05; 0.993 at 0.01), but among singleton actionable "acts" the error is large: alpha=0.10 gives 13 unsafe of 128 acts (10%); alpha=0.05 gives 8 of 116 (6.9%); only alpha=0.01 gets near the current floor (1 unsafe of 59 acts). Set coverage does not control the unsafe-action rate.
- Where the 0.99 comes from (repo files): the rule is "lowest floor in 0.50..0.99 at which no row in any view is decided unsafely" over LOGO plus five seen-vocabulary repeats; the grid ends at 0.99; C was chosen from a grid ending at 100 (log-loss still falling: 0.3999 at C=30, 0.398 at C=100) on the same out-of-fold scores later used for reporting; the highest-scoring `other` row out of fold is "Name mismatch between Aadhaar and bank record" at 0.965 for an actionable class (`eval/reason_classifier_summary.json`, `hardest_other_rows_out_of_fold`); the summary states the floor was "selected on all train_eval rows, dominated by author-written text; only 2 of the other-class rows are external".

### Inferences
- Chow's rule reading (standard statement, not re-verified against the 1970 paper in this session): reject when max posterior < 1 - d, where d is abstention cost relative to error cost. A 0.99 floor is Chow-optimal only if a wrong action is about 100 times as costly as an abstention and the probabilities are calibrated. Probabilities in the 0.7-0.9 band are not, so the floor has no decision-theoretic derivation, only an empirical one. This is the sentence to say before a reviewer says it.
- Class reweighting changes the prior implicit in the posterior; probabilities are calibrated to the reweighted class mix, not the deployed mix. The measured ECE difference (0.072 vs 0.048) is small and statistically unresolved at n=270. Do not claim "calibrated"; claim "reliable above 0.9, over-confident between 0.7 and 0.9".
- Recommended procedure (about half a day, script already written): (1) keep the existing LOGO out-of-fold probabilities; (2) plot the risk-coverage curve and reliability diagram (`risk_coverage_ltt.py` writes both; example image saved as `risk_coverage_example.png`), marking the shipped floor; (3) fix alpha and delta in advance (for example alpha=2%, delta=5%) and pick the floor by the fixed-sequence Clopper-Pearson rule; (4) report the bound at the shipped floor in plain words ("0 unsafe of 270; true unsafe rate at most about 1.1% at 95%, about 5.5% if the 53 groups are the independent units"); (5) state the guarantee assumes the deployment rows resemble the held-out groups, which text from a bank's own reason field may not; (6) keep 0.99 as the shipped floor if the priority is silence over error (it is the most conservative point and is not contradicted by anything), but describe it as chosen from the curve, with 0.90 as the measured alternative (about 1.1% observed selective risk, about 58% coverage).
- Skip Platt/isotonic and skip MAPIE for this decision. If a reviewer asks for "conformal", the honest answer is the table above: conformal sets control miscoverage, and risk control (Learn-then-Test or Conformal Risk Control) is the variant that targets the unsafe-action rate.
- ECE with 10 bins on 270 rows is a noisy plug-in estimate; show the reliability table with counts instead of leaning on a single ECE number.

### Gaps
- The Learn-then-Test and Clopper-Pearson guarantees assume exchangeable rows; this corpus is clustered by group and mostly template-written, so the bounds are indicative, not guarantees for real bank text. A cluster bootstrap I tried was degenerate (zero-inflated), so I did not use it.
- sklearn 1.5.2 (project) has no built-in temperature scaling; the guide I read describes it for newer releases. I did not verify the version in which it was added.
- I did not verify the 2024 journal version of the Hendrickx survey; only the arXiv listing is cited.
- For Learn then Test I fetched only the abstract; the fixed-sequence testing procedure I implemented is my application of the paper's multiple-testing framing, not a procedure I read in the paper's text.

---

## 4. Very small, templated text data; group-wise CV; augmentation, pretrained models, and Indian-language support

### Takeaway
Leave-one-group-out is the right design and is already in place; the remaining attacks are single-labeller labels, template leakage between train and eval rows within a group, and an acts-on-1-in-17 usefulness gap. For Hindi/Tamil/Kannada, rule-based transliteration to Latin in front of the existing char n-gram model is the cheapest route (smoke test below), while multilingual encoders are feasible offline on CPU but need a labelled multilingual test set that does not yet exist. Augmentation is not justified for evaluation and risky for training.

### Cited Findings
- Roberts et al. (2017, Ecography 40:913-929): ignoring dependence structure in cross-validation seriously underestimates predictive error; blocked CV is "nearly universally more appropriate" when predicting to new data, and should be used wherever dependence exists — [Roberts et al. 2017](https://doi.org/10.1111/ecog.02881)
- Kapoor and Narayanan: a survey of 17 fields found leakage affecting 329 papers (taxonomy of eight leakage types); in their case study, complex models failed to beat logistic regression once leakage was removed; they propose "model info sheets" for reporting — [Kapoor and Narayanan](https://arxiv.org/abs/2207.07048)
- Elangovan, He and Verspoor (EACL 2021): train-test overlap inflates NLP scores because memorisation looks like generalisation — [Elangovan et al.](https://aclanthology.org/2021.eacl-main.113)
- SetFit: few-shot fine-tuning of Sentence Transformers on a small number of text pairs reaches accuracy comparable to heavier methods, and swapping the backbone enables multilingual use — [SetFit](https://arxiv.org/abs/2209.11055)
- MuRIL (Google): Apache-2.0; 17 Indian languages including Hindi, Tamil, Kannada; pre-trained with translated and transliterated pairs; claims to beat mBERT on XTREME; parameter count and file size not stated on the card — [MuRIL model card](https://huggingface.co/google/muril-base-cased); [MuRIL paper](https://arxiv.org/abs/2103.10730)
- IndicBERT v2 (AI4Bharat): MIT licence, 278M parameters, ACL 2023, trained on a 20.9B-token corpus over 24 languages; evaluated on IndicXTREME; the card does not mention romanised input — [IndicBERT v2 card](https://huggingface.co/ai4bharat/IndicBERTv2-MLM-only); [paper](https://arxiv.org/abs/2212.05409)
- LaBSE: Apache-2.0, about 0.5B parameters, maps 109 languages to one vector space — [LaBSE card](https://huggingface.co/sentence-transformers/LaBSE); [paper](https://arxiv.org/abs/2007.01852)
- Multilingual E5: small, base and large variants, released 2023, technical report 2024; the arXiv page links CC BY 4.0 for the paper and does not state the weights' licence; a search snippet reported MIT licence, 94 languages, 12 layers and 384-dim embeddings for the small model, which I could not confirm from the model card itself — [mE5 report](https://arxiv.org/abs/2402.05672); [model page](https://huggingface.co/intfloat/multilingual-e5-small)
- AI4Bharat IndicXlit / Aksharantar: MIT licence, about 11M-parameter transformer, 21 languages including Hindi, Kannada, Tamil, both Roman-to-native and native-to-Roman models, PyPI package `ai4bharat-transliteration`; the page does not state CPU feasibility — [IndicXlit GitHub](https://github.com/AI4Bharat/IndicXlit); [Aksharantar paper](https://arxiv.org/abs/2205.03018)
- Dakshina dataset: native-script and Latin-script text for 12 South Asian languages with attested romanisations (so one word can have several Latin spellings) — [Dakshina](https://arxiv.org/abs/2007.01176)

### Own measurements
- Seen-vocabulary random CV versus LOGO on author-written rows (`eval/reason_classifier_summary.json`): argmax accuracy 0.886 (5x5-fold) versus 0.816 (LOGO); actionable coverage at 0.99 of 0.32 versus 29/127 = 0.23. Template sharing inflates the random-CV number by about 7 accuracy points, which supports using group splits.
- Dataset facts from the repo (`data/reasons/README.md`): 274 rows, 223 author-written (written by the assistant that built the classifier), 35 fetched-and-substring-verified institutional/reported rows, 16 other rows (5 `source_verbatim`, 7 `source_paraphrase`, 4 `user_brief` held out as test-only); labels anchor to the author's own `REASON_CODE_MAP`; no second person has labelled any row.
- Transliteration smoke test (`translit_test.py`; `indic-transliteration` 2.3.82 installed in an isolated directory; phrases written by me, an LLM, so this is a demonstration not evidence; n=10: 4 Hindi, 3 Tamil, 3 Kannada): in native script all 10 return `no_known_vocabulary` and abstain. After ISO 15919 transliteration and diacritic folding, 8 of 10 reach the correct top class (Hindi 4/4, Tamil 2/3, Kannada 2/3), but none clears 0.99 (maximum 0.98, "pahani illa"). Pitfall: the default `sanscript.TAMIL` scheme maps Tamil to voiced/aspirated forms ("bhadhdha" for பட்டா); the `TAMIL_SUB` scheme gives the right "paṭṭā"/"patta".

### Inferences
- The group-wise design already addresses the leakage reviewers raise most. What remains: (a) labels and text share an author, so the model may be learning the author's convention; (b) rows inside a group are template variants, so "group" is the right unit but "source document" is the right unit for the 35 external rows; (c) no inter-annotator agreement. Fix (c) with a second annotator on at least 60 randomly chosen rows and report Cohen's kappa (about 2-3 hours with a willing second reader); this converts "label anchored to the author's mapping" into "label agreed by two readers".
- Report three strata in separate tables (as the repo already does) and add one sentence that the only claim about real text is the 35 verified rows: top-1 31/35 (88.6%, Wilson 95% [0.74, 0.955]) with 1 of 17 actionable acted on. Freeze that 35-row stratum as a test-only set and never touch it when choosing C or the floor (currently the floor and C are chosen on all `train_eval` rows including those 35).
- Augmentation: not justified for evaluation. For training, paraphrase or noise augmentation of a row must inherit that row's group, or it recreates template leakage; with a char n-gram LR the benefit is small and unmeasured. I found no source showing augmentation helps this class of problem, so I would not add it.
- Indian-language routes, ordered by cost: (1) transliteration + existing model (about 3-4 hours): handles Hindi/Tamil/Kannada land-record terms because the vocabulary that matters (patta, chitta, adangal, pahani, RTC, khatauni) is already in the Latin training set; it does not translate function words, so "not available" in Tamil will not map. Aksharantar/IndicXlit native-to-Roman is an alternative if a learned model is wanted. (2) Multilingual sentence encoder (LaBSE or multilingual-e5, 0.1-0.5B parameters, Apache-2.0/MIT, CPU-capable for short phrases once weights are cached; my CPU latency is an unmeasured estimate) with a logistic head, or SetFit: about 1-2 days including building a translated test set. MuRIL (Apache-2.0) and IndicBERT v2 (MIT, 278M; the card is titled "MLM-only") are general pre-trained encoders rather than sentence-embedding models as far as I could verify, so using them well means fine-tuning, which 270 rows barely supports. (3) Do nothing and state the scope: the repo's present "cannot read Devanagari, Tamil, Kannada" disclosure is already the honest position.
- Whichever route, the missing asset is a labelled Hindi/Tamil/Kannada test stratum (30-60 phrases translated by a native speaker, test-only). Without it any Indian-language claim is untestable.

### Gaps
- No source found comparing char n-gram, transliteration, and multilingual-encoder routes on short Indian-language banking phrases; the ordering above is my judgement.
- MuRIL parameter count, mE5-small parameter count and licence on the model card, IndicXlit CPU latency, and `indic-transliteration` licence were not verified (its PyPI page would not load; I only confirmed the package installs and runs).
- Whether Indian bank staff write refusal reasons in English, Roman-script vernacular, or native script is unknown to me; no source retrieved. This decides how much the Indic-script gap matters.

---

## 5. SHAP-argmax as "ground attribution"

### Takeaway
The author is right to restrict it to a flagged last-resort fallback, but the published 74% hides a much worse fact: in my replication SHAP-argmax recovers only 8 of 118 landholding refusals (6.8%), the ground the project exists to protect, and the aggregate barely beats a constant guess. Frame it as "model attribution of the stand-in", never as the lender's reason.

### Cited Findings
- Kumar et al. (ICML 2020): mathematical problems arise when Shapley values are used as feature-importance measures; fixing them induces further complexity such as the need for causal reasoning; the explanations do not suit human-centric goals — [Kumar et al. 2020](https://arxiv.org/abs/2002.11097); [PMLR 119:5491-5500](https://proceedings.mlr.press/v119/kumar20e.html)
- Rudin (Nature Machine Intelligence 1:206-215, 2019): in high-stakes settings use inherently interpretable models rather than explaining black boxes — [Rudin 2019](https://arxiv.org/abs/1811.10154)
- Slack et al. (2019/2020): a scaffolding technique lets a biased classifier produce innocuous-looking LIME/SHAP explanations while remaining biased (perturbation-based explainers; this is about the explained party being adversarial, not about TreeSHAP's maths) — [Fooling LIME and SHAP](https://arxiv.org/abs/1911.02508)
- Huang and Marques-Silva (2023, "The Inadequacy of Shapley Values for Explainability"): Shapley values can give provably misleading information about which features matter — [Huang and Marques-Silva](https://arxiv.org/abs/2302.08160)
- Sundararajan and Najmi (2020): there are many operationalisations of the Shapley value for attribution, they can differ greatly, and some assign credit to features a model never uses — [The many Shapley values](https://arxiv.org/abs/1908.08474)
- Barocas, Selbst and Raghavan (FAT* 2020): feature-based "principal reason" and counterfactual explanations rest on easily overlooked assumptions; they link these to the "principal reason" explanations required by US credit law — [Hidden assumptions](https://arxiv.org/abs/1912.04930)
- Ustun, Spangher and Liu (FAT* 2019): "recourse" (what an applicant can change to flip a decision) is a distinct, actionable-variable notion for credit scoring — [Actionable Recourse](https://arxiv.org/abs/1809.06514)

### Own measurements (script `shap_baseline.py`, saved `models/risk_xgb.json`, native `pred_contribs`)
- All 1,713 denials with a recorded reason in `data/synth/kcc_applications.csv`: recorded-reason mix after `REASON_CODE_MAP`: credit_score 1,141 (66.6%), prior_default 448 (26.2%), landholding 118 (6.9%), existing_emi 6 (0.35%).
- SHAP-argmax matches the recorded ground on 77.3% of all denials (author reports 74% on a 1,000-row sample; my three samples gave 77.4% and 77.6%; the difference is not explained and may be pipeline-path or sampling). A constant guess "credit_score" scores 66.6%, so the lift is 10.7 points; Cohen's kappa 0.60.
- Per recorded ground: prior_default 448/448 = 100% (deterministic prudential trigger in the generator, so trivial); credit_score 875/1,141 = 76.7%; existing_emi 2/6; landholding 8/118 = 6.8%. SHAP names credit_score for 75 of the 118 landholding refusals, because those applicants have credit scores of 331-599 (mean 544) and the label logit carries only a weak log-hectares term.
- The model's top contributor is a property of the stand-in's fitted function, which the generator's label does not encode for landholding refusals; the recorded reason is separately set by hand in the generator (docstring: "Category mix set by hand").

### Inferences
- A global argmax of Shapley values answers "which feature moved this prediction furthest from the average prediction", not "which condition caused the decision" or "which reason the lender relied on". It is relative to a base value, not to the 0.5 decision threshold, and is a different question from the smallest change that flips the decision. A lender's recorded reason is the legally relevant fact; SHAP is a model-side proxy at best.
- Defensible framing: "Where no reason was recorded, the system reports which input most raised the stand-in model's predicted default risk. This is a property of the model, not a finding about the lender's reason, and is labelled inferred; no violation is asserted on it alone." Add "agreement with recorded reasons: 77% overall, but 6.8% for landholding refusals, the ground V2 protects; constant-guess baseline 67%." The certificate wording should already say "inferred"; confirm it never feeds a violation rule without a human step.
- Cheapest strengthening (about 2 hours): report the per-ground recall table and the baseline beside the 74%; optionally add a counterfactual check (smallest change in landholding or credit score that flips the stand-in's decision, as in Ustun et al.) as a second, differently-biased signal and abstain when the two disagree. Do not add a stability analysis of SHAP under correlated features unless time allows; Kumar et al. already give the argument.
- Slack et al. matters in a different way here: an audited lender is an adversary with an incentive to present a clean explanation, another reason the fallback must not be treated as evidence about the lender.

### Gaps
- I did not reproduce the author's 74% exactly (my figure is 77.3% on all denials).
- I did not trace the author's `audit()` path for "inferred" grounds beyond `eval/evaluate.py`, so I cannot say whether some denial subsets take another path.
- No published critique specific to using TreeSHAP for "reason codes" in Indian lending was found.

---

## 6. Synthetic-data validity

### Takeaway
Matching published marginals shows the generator is anchored to NSS tables; it does not validate joint structure or the label. The strongest honest position is that the corpus is a test fixture for the audit logic, not evidence about lender behaviour, and that no train-on-synthetic-test-on-real check is possible because no real labelled Indian farm-loan data was found. Add one hold-out cross-tabulation check and a label-sensitivity analysis.

### Cited Findings
- Esteban et al. (2017) describe the protocol of generating a labelled synthetic training set and evaluating on a real test set the performance of a model trained on the synthetic data, "and vice-versa" (train-on-synthetic-test-on-real and its reverse); the abstract does not use the acronym TSTR — [Esteban et al.](https://arxiv.org/abs/1706.02633)
- Alaa et al. (ICML 2022): sample-level metrics alpha-precision, beta-recall and authenticity separate fidelity, diversity and generalisation for synthetic data — [Alaa et al.](https://proceedings.mlr.press/v162/alaa22a.html)
- Jordon et al. (2022, "Synthetic Data - what, why and how?"): an explainer on synthetic data technologies with a privacy focus that flags nuances easy to overlook in deployment; I could not confirm from the abstract that it covers fidelity/utility evaluation — [Jordon et al.](https://arxiv.org/abs/2205.03257)

### Own measurements and repo facts
- The generator draws state, landholding, tenancy category, loan amount, income and activity from NSS 77th-round statements, fits the credit-score mean per size class to reproduce the NSS Statement 5.8 institutional-credit share, and marks credit_score, bank_decision and deny_reason_code as modelled ("Category mix set by hand. No published distribution of adverse-action reason codes ... exists") — `src/data/augment.py` docstring
- The label `repay_default_risk` is a simple logistic function of four inputs (see section 2); it contains no interaction and no farmer category effect. Any tree model learns that function plus noise; the in-domain AUC cannot exceed 0.684.
- The repo's `calibration_report` compares generated marginals to the published tables (`src/data/augment.py`); it does not test any joint or cross-tabulated quantity that was not used for fitting.

### Inferences
- Why marginals do not suffice: a generator can match every one-way table and still have any dependence structure between landholding, income, tenancy and credit score, and any label mechanism. The marginals constrain the inputs; nothing constrains the repayment label or the reason codes except the author's assumptions.
- Extra checks that would satisfy a sceptical examiner (all feasible in a day): (1) hold out one published NSS cross-tabulation that is not used for fitting (for example the institutional-share-by-state table, if it is not in the calibration; the repo has `nss77_loan_source_by_state.csv`, whether the generator uses it for fitting was not checked) and report the maximum absolute difference in shares between synthetic and published; (2) a label-sensitivity analysis: vary the label-logit coefficients and the reason-code mix over a plausible grid and show that the audit's headline results (violations detected, certificate integrity) do not change, which also shows the audit does not depend on the stand-in's accuracy; (3) state the ceiling AUC (0.684) beside the achieved 0.65.
- Suggested caveat wording is in the wording section below.

### Gaps
- No real labelled Indian farm-loan data found, so train-on-synthetic-test-on-real cannot be run on India; running it on German Credit is meaningless for this question.
- I did not retrieve a standard fidelity-metric toolkit page (for example SDMetrics) to cite for column-pair and joint-distribution checks.

---

## 7. Fairness: using tenant status (`farmer_category`) in the stand-in risk model

### Takeaway
It is a framing problem more than a performance problem. The generator's label does not depend on `farmer_category`, the feature carries about 4% of the model's mean attribution and removing it changes AUC by an amount below noise, so removing it costs nothing and removes the easiest objection; or keep it deliberately as a labelled "discriminating lender" test case.

### Cited Findings
- Corbett-Davies et al. (JMLR 24, 2023): formal fairness definitions fall into two families, those constraining decision effects on disparities and those constraining the effect of protected characteristics on decisions; the authors argue both families typically produce strongly Pareto-dominated policies and that fairness analysis should address context-specific consequences — [The Measure and Mismeasure of Fairness](https://arxiv.org/abs/1808.00023)
- German Credit is a standard but contested fairness benchmark; its sex variable is not recoverable and its documentation was wrong — [Fabris et al. 2022](https://arxiv.org/abs/2202.01711); [Grömping 2019](http://www1.beuth-hochschule.de/FB_II/reports/Report-2019-004.pdf)

### Own measurements (script `shap_baseline.py`)
- The label logit (`_default_label`) uses prior_default, DTI above 0.6, credit_score and log(hectares); `farmer_category` is not in it.
- XGBoost without `farmer_category`: AUC 0.6354 +/- 0.0196 versus 0.6390 +/- 0.0193 with it (20 random splits); difference is well below one SD. Mean |SHAP| share of `farmer_category` is 4.1% (rank 8 of 12); it is the SHAP argmax for 43 of 1,713 denials (2.5%).
- On German Credit, removing `personal_status_sex` and `foreign_worker` does not reduce repeated-CV AUC (0.7914 vs 0.7894).

### Inferences
- The model learns tenancy only as a correlate of landholding and credit score (tenants hold less land); dropping the column does not remove that proxy, so "fairness through unawareness" is not claimed. The rule base, not the stand-in, is what tests tenant-based refusals.
- Framing for a project about protecting tenants: the stand-in plays "a lender whose engine may or may not use tenancy". Two clean options: (a) exclude `farmer_category` from the stand-in's features and say so (one line, one retrain, no measurable cost, defensible); (b) keep it and label the run an "adversarial lender" scenario used to show the audit catches tenancy-driven refusals. Do not leave it in silently as if it were a neutral modelling choice.
- Use of German Credit's `personal_status_sex` and `foreign_worker` as predictors in the benchmark is a similar, smaller objection; exclude them (no AUC cost) or note why they were retained.

### Gaps
- No Indian regulatory source on use of tenancy as a credit variable was retrieved; the legal framing belongs with the legal researchers.
- I did not measure proxy leakage (for example predicting tenancy from the other eleven features).

---

## Deliverable 1 and 2: Prioritised weaknesses, with exact fix, safer wording, and effort

Likelihood is my judgement of how likely a reviewer is to raise it. Effort: S under 2 hours, M half a day, L 1-2 days.

1. **0.82 is "the only external evidence"** (Likelihood: very high). Single 250-row split (CI [0.77, 0.88]); typical AUC 0.79; LR matches it; unrelated, 1973-75, oversampled, accepted-only data. Fix: replace with 5x10 repeated CV mean 0.79 (SD about 0.03), add LR baseline, add Taiwan-default and Give-Me-Some-Credit runs; report intervals. Wording below (W1). Effort S-M (`german_ci.py`).
2. **Synthetic labels are the author's model; AUC 0.65 is self-consistency** (very high). Fix: state ceiling 0.684 beside 0.65; reframe stand-in as a system under audit; add label-sensitivity analysis and one held-out NSS cross-tab check. Wording W4. Effort M.
3. **SHAP-argmax 74% "flatters"** (very high; the author already concedes it). Fix: report per-ground recall (landholding 8/118 = 6.8%), constant-guess baseline 66.6%, kappa 0.60, investigate why 77.3% not 74%; keep "inferred" label; never trigger a violation on it alone. Wording W3. Effort S.
4. **0.99 floor is hand-chosen, set on the same data it is reported on, and not a calibrated probability** (high). Fix: risk-coverage curve plus Clopper-Pearson bounds; Learn-then-Test fixed-sequence floor (alpha=2% gives 0.895, 58% coverage, versus 0.99, 21%); freeze the 35 external rows as test-only; state the 0.99 is chosen, with its bound. Wording W2. Effort S-M (`risk_coverage_ltt.py`).
5. **Text data are small, mostly author-written, labelled by one person** (high). Fix: second annotator on at least 60 rows, report Cohen's kappa; report LOGO as the headline and random-CV as optimistic (0.886 vs 0.816); freeze external test stratum; group external rows by source document. Effort M.
6. **"Acts on about 1 in 17"; Indic scripts unsupported** (high for the Indian-language claim). Fix: transliteration front-end (smoke test: 8/10 top-class correct, 0/10 above 0.99) as a bounded improvement, and keep the scope disclosure; a multilingual encoder only with a translated native-speaker test set. Effort M (translit), L (encoder).
7. **German Credit documentation errors** (medium). Fix: state "1973-75 regional bank, 30% bad by sampling (about 5% actual), accepted applicants only"; correct the JSON note (published coding is 1 = good, 2 = bad); cite Grömping 2019; optionally rerun on South German Credit (UCI 573); drop or justify `personal_status_sex` and `foreign_worker` (no AUC cost). Effort S.
8. **Tenant status as a model input** (medium; higher with a fairness-minded examiner). Fix: remove `farmer_category` from the stand-in's features and retrain, or declare an adversarial-lender scenario. Effort S.
9. **Calibration of balanced LR** (medium-low). Fix: show reliability table (reliable above 0.9, over-confident 0.7-0.9); do not claim calibrated; do not add Platt/isotonic at n=270. Effort S.
10. **Hyper-parameter and floor chosen at grid edges on the evaluation data** (low-medium). Fix: extend grid beyond C=100 or state it; select hyper-parameters in an inner loop. Effort S.
11. **Accuracy 0.812 headline and ordinal-coded categoricals** (low). Fix: report AUC only (with CI), mention the 5:1 cost matrix; encode categoricals as one-hot or native categorical. Effort S.

## Deliverable 2b: Exact safer wording

- **W1 (benchmark).** "To check that the training pipeline is not broken, the same XGBoost configuration (250 trees, depth 4, learning rate 0.08, not tuned on this data) was fitted to the UCI Statlog German Credit data (1,000 real loans from a southern-German bank, 1973-75; bad loans oversampled to 30%, about 5% in the lender's book; accepted applicants only). Over 5x10 repeated stratified 5-fold cross-validation it achieves AUC 0.79 (SD across folds 0.03), within the 0.75-0.81 range published for this data set (Lessmann et al. 2015) and indistinguishable from logistic regression (0.79). A single 75/25 split gave 0.82 (95% CI 0.77-0.88) and is a favourable draw. This shows the code ranks real borrowers by risk about as well as standard methods can on a small credit table. It is not evidence that the model predicts farm-loan repayment in India."
- **W2 (reason classifier floor).** "The classifier proposes a ground only when the top class is landholding or credit_score and its probability is at least 0.99. The 0.99 is an operating point chosen from a risk-coverage curve, not a calibrated probability. In leave-one-group-out evaluation (n=270, 53 groups) it made 0 unsafe decisions; the 95% upper bound on the unsafe-decision rate is about 1.1% per row (about 5.5% if the 53 groups are treated as the independent units). It names the correct ground for about 21% of actionable refusals; on 35 externally sourced phrasings it ranked the right ground first 31 times but acted on 1 of 17 actionable cases. It is safe and nearly silent; it is not shown to be useful on a bank's own text."
- **W3 (SHAP fallback).** "When the lender records no reason, the system reports which input most raised the stand-in model's predicted default risk, marks it 'inferred', and asserts no violation from it. This is a property of the stand-in model, not a finding about the lender's reason. On the synthetic corpus it matches the recorded ground 77% of the time against a 67% constant-guess baseline, and only 7% of the time for landholding refusals; recorded reasons are therefore the primary source and the fallback is a last resort."
- **W4 (synthetic data).** "The 5,000-application corpus is generated: applicant attributes are drawn from published NSS 77th-round (2019) tables, and credit score, lender decision, reason code and repayment outcome are modelled by the author. Matching published one-way tables does not validate joint dependencies or the labels, and no real labelled Indian farm-loan data was available for train-on-synthetic-test-on-real. The corpus is a test fixture for the audit logic; its risk model stands in for the lender's engine and is not claimed to predict repayment (its AUC of 0.65 is near the 0.68 ceiling set by label noise in the generator)."
- **W5 (fairness).** "The stand-in risk model does not use tenant status as an input. The audit tests whether a lender refused a farmer because of landholding or tenancy; it does not model lender intent." (If the feature stays: "The stand-in uses farmer_category to represent a lender whose engine may use tenancy; this is a test scenario, not a recommendation.")
- **W6 (Indic scripts).** "The classifier reads Latin-script text only. Hindi, Tamil and Kannada script is transliterated to Latin before classification in a bounded smoke test (8 of 10 phrases reach the correct top class, none above the acting floor); no accuracy claim is made for Indic-script text."

## Deliverable 3: Key citations with working URLs

Verification status. Fetched and read this session: UCI 144 and 573, Grömping, Lessmann, Gunnarsson, OpenML task 31, Fabris, Rudin, Slack, Huang and Marques-Silva, Barocas et al., Sundararajan and Najmi, Ustun et al., Learn then Test, Conformal Risk Control, Hendrickx, scikit-learn calibration, Guo et al., Kumar-Liang-Ma, Kapoor and Narayanan, SetFit, MuRIL (card and paper), IndicBERT v2 (card and paper), LaBSE (card and paper), mE5 (paper page), IndicXlit, Dakshina, Esteban, Jordon, Corbett-Davies et al., Fed SR 26-2. Confirmed only from search-result summaries (existence and bibliographic details agree across results, page not opened): Kumar et al. 2020 (arXiv and PMLR), Chow 1970, Geifman and El-Yaniv, Angelopoulos and Bates tutorial, MAPIE pages, Hanley and McNeil, DeLong et al., Roberts et al., Elangovan et al., Alaa et al., NSS 77th-round summary, microdata.gov.in, NAFIS, VDSA, IHDS-II, SR 11-7 page, KPMG FREE-AI summary, the mE5 model page.

Dataset and benchmarks
- Hofmann (1994), UCI Statlog German Credit, DOI 10.24432/C5NC77: https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data
- Grömping (2019), South German Credit Data: Correcting a Widely Used Data Set, Report 4/2019: http://www1.beuth-hochschule.de/FB_II/reports/Report-2019-004.pdf
- South German Credit (UCI, DOI 10.24432/C5QG88): https://archive.ics.uci.edu/dataset/573
- Lessmann, Baesens, Seow, Thomas (2015), EJOR 247(1):124-136: https://crc.business-school.ed.ac.uk/sites/crc/files/2023-10/Benchmarking-State-of-the-Art-Classification-Algorithms-for-Credit-Scoring-Lessmann-Seow-Baesens-and-Thomas.pdf (DOI https://doi.org/10.1016/j.ejor.2015.05.030)
- Gunnarsson, vanden Broucke, Baesens, Oskarsdottir, Lemahieu (2021), EJOR 295:292-305: https://lirias.kuleuven.be/retrieve/612680
- OpenML credit-g task 31 evaluation listing: https://www.openml.org/api/v1/json/evaluation/list/function/area_under_roc_curve/task/31/limit/15/sort_order/desc
- Fabris et al. (2022), Algorithmic Fairness Datasets: the Story so Far: https://arxiv.org/abs/2202.01711
- Hanley and McNeil (1982): https://math.ucdavis.edu/~saito/data/roc/hanley-mcneil-auc.pdf ; DeLong et al. (1988) record: https://scholars.duke.edu/publication/712661

Selective classification, calibration, conformal
- Chow (1970), IEEE Trans. Inf. Theory 16(1):41-46 (bibliographic record): https://dblp.org/pid/85/786
- Geifman and El-Yaniv (2017): https://arxiv.org/abs/1705.08500
- Hendrickx et al., ML with a reject option survey: https://arxiv.org/abs/2107.11277
- Learn then Test: https://arxiv.org/abs/2110.01052 ; Conformal Risk Control: https://arxiv.org/abs/2208.02814 ; Gentle Introduction: https://arxiv.org/abs/2107.07511
- MAPIE: https://mapie.readthedocs.io/en/stable/generated/mapie.classification.SplitConformalClassifier.html and https://mapie.readthedocs.io/en/latest/content/conformal-prediction/classification/
- scikit-learn probability calibration: https://scikit-learn.org/stable/modules/calibration.html
- Guo et al. (2017): https://arxiv.org/abs/1706.04599 ; Kumar, Liang, Ma (2019): https://arxiv.org/abs/1909.10155

Explanations
- Kumar et al. (2020): https://arxiv.org/abs/2002.11097 ; Rudin (2019): https://arxiv.org/abs/1811.10154 ; Slack et al.: https://arxiv.org/abs/1911.02508 ; Huang and Marques-Silva: https://arxiv.org/abs/2302.08160 ; Sundararajan and Najmi: https://arxiv.org/abs/1908.08474 ; Barocas, Selbst, Raghavan: https://arxiv.org/abs/1912.04930 ; Ustun et al.: https://arxiv.org/abs/1809.06514

Small text data, leakage, Indic NLP
- Roberts et al. (2017): https://doi.org/10.1111/ecog.02881 ; Kapoor and Narayanan: https://arxiv.org/abs/2207.07048 ; Elangovan et al.: https://aclanthology.org/2021.eacl-main.113 ; SetFit: https://arxiv.org/abs/2209.11055
- MuRIL: https://huggingface.co/google/muril-base-cased and https://arxiv.org/abs/2103.10730 ; IndicBERT v2: https://huggingface.co/ai4bharat/IndicBERTv2-MLM-only and https://arxiv.org/abs/2212.05409 ; LaBSE: https://huggingface.co/sentence-transformers/LaBSE and https://arxiv.org/abs/2007.01852 ; multilingual-e5: https://arxiv.org/abs/2402.05672
- IndicXlit/Aksharantar: https://github.com/AI4Bharat/IndicXlit and https://arxiv.org/abs/2205.03018 ; Dakshina: https://arxiv.org/abs/2007.01176

Synthetic data, fairness, regulation, data sources
- Esteban et al.: https://arxiv.org/abs/1706.02633 ; Alaa et al.: https://proceedings.mlr.press/v162/alaa22a.html ; Jordon et al.: https://arxiv.org/abs/2205.03257
- Corbett-Davies et al.: https://arxiv.org/abs/1808.00023
- Fed SR 26-2 (supersedes SR 11-7): https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm ; SR 11-7: https://www.federalreserve.gov/supervisionreg/srletters/sr1107.htm
- NSS 77th round summary: https://wagtail.ruralindiaonline.org/en/library/resource/situation-assessment-of-agricultural-households-and-land-and-livestock-holdings-of-households-in-rural-india
- Indian household credit data: https://microdata.gov.in/NADA/index.php/catalog/70/study-description ; https://ckandev.indiadataportal.com/dataset/37e176c0-1f82-4839-834a-9b1b22784bfb ; https://vdsa.icrisat.org/vdsa-vls.aspx ; https://www.icpsr.umich.edu/web/DSDR/studies/36151
- RBI FREE-AI (secondary summary only): https://kpmg.com/in/en/insights/2025/08/rbi-free-ai-committee-report-on-framework-for-responsible-and-ethical-enablement-of-artificial-intelligence.html

Not verified and therefore not relied on: Fawcett (2006) "An introduction to ROC analysis", Pattern Recognition Letters 27(8):861-874 (exists; wording on class skew not retrieved); the Hendrickx survey's 2024 journal version; the mE5-small model card.

## Deliverable 4: Five hostile reviewer questions on the ML part, with concise accurate answers

1. **"Your only external evidence is AUC 0.82 on 250 rows from a 1970s German bank. Why should I believe this configuration works for Indian farm credit?"**
   You should not infer that, and the project does not claim it. The German run checks the pipeline on real outcomes: one split gives 0.82 with a 95% CI of about 0.77-0.88, and repeated CV gives 0.79 (SD 0.03), inside the published 0.75-0.81 band (Lessmann et al. 2015) and equal to logistic regression. The data are 1973-75, bad loans oversampled to 30%, accepted applicants only (Grömping 2019). No real labelled Indian farm-loan data exists publicly. The audit's results do not depend on the stand-in's accuracy, because the stand-in is the system under audit.

2. **"Why 0.99? Is that a calibrated probability, and where does 'zero unsafe' come from?"**
   It is an operating point read off a risk-coverage curve, not a calibrated probability: held-out probabilities are reliable above 0.9 but over-confident between 0.7 and 0.9 (0.80 predicted, 0.66 observed). "Zero unsafe" means 0 of 270 held-out rows (leave-one-group-out), which bounds the true rate at about 1.1% (95%); 0 of 32 acts bounds the rate among acts at 8.9%; the 3 external acts bound nothing useful (63%). A Learn-then-Test choice at a 2% target would pick about 0.895 and cover roughly 58% of actionable refusals instead of 21%; 0.99 is kept as the more conservative point.

3. **"SHAP-argmax matches 74%. Against what baseline, and does it find the landholding refusals the project exists for?"**
   A constant guess of "credit_score" already scores about 67% on the synthetic corpus, and my replication of the argmax gives 77% overall. For landholding refusals it matches 8 of 118 (6.8%), because the stand-in's label logic does not encode that refusal. SHAP explains the stand-in's prediction, not the lender's reason (Kumar et al. 2020; Barocas et al. 2020); so it is a flagged last-resort fallback that asserts no violation, and the recorded reason is primary.

4. **"The reason classifier is trained and tested on text written by one person. Isn't 31 of 35 and zero unsafe just memorised templates?"**
   Evaluation holds out whole record types and procedural families (53 groups), which removes within-group template leakage; the gap to random CV is measurable (author-written argmax accuracy 0.886 random versus 0.816 group-held-out). The only statement about real text rests on 35 verbatim-verified external phrasings: top-1 correct 31/35 (88.6%, Wilson 95% [0.74, 0.955]), but it acted on 1 of 17 actionable cases. Labels share an author and have no second reader; that limit is real, and the planned fix is a second annotator and Cohen's kappa on at least 60 rows.

5. **"The synthetic labels are invented and the risk model uses tenancy. Isn't the whole ML evaluation circular and discriminatory?"**
   The labels are modelled and the report says so; the in-domain AUC (0.65) is close to the 0.684 ceiling the generator's own logit allows, so it measures nothing about real lenders. The generator's label has no tenancy term; removing `farmer_category` changes AUC from 0.639 to 0.635 (within noise), and it carries 4% of mean attribution. The recommended position is to drop it from the stand-in or label the run an "adversarial lender" scenario. The corpus validates the audit logic's plumbing, not lender behaviour; marginals match NSS 77th-round tables, but joint structure and labels are assumptions, tested by sensitivity analysis rather than claimed correct.

## Supporting scripts (this folder)

`ml_evaluation_scripts/` contains the five scripts used for the own measurements; run each from the repository root: `german_ci.py` (about 2 minutes), `reason_cal.py` (about 1 minute), `risk_coverage_ltt.py` (seconds, writes `risk_coverage.png`), `shap_baseline.py`, `translit_test.py` (needs `pip install indic-transliteration`). `risk_coverage_example.png` is the output of the third.
