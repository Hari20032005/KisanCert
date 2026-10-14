
H("7.9  The Golden Cases in Detail")
P("Track A is the only evidence that can show the reading of the law to be "
  "wrong, so it deserves more than a headline. Twenty-two cases were written "
  "by hand from the instrument text before the engine was run. Table 7.7 gives "
  "a representative sample with the provision each exercises.", indent=True)
TABLE(ch, "A Sample of the Twenty-Two Independent Golden Cases", [
 ["Case", "Facts", "Provision exercised", "Expected"],
 ["G01", "Owner-cultivator, 1.2 ha, crop production, approved",
  "KCC-MC para 4; PSL farm credit", "Approve, entitled"],
 ["G02", "Entitled farmer approved but collateral taken at Rs 1,20,000",
  "Collateral-free ceiling in force", "Approve with a breach recorded"],
 ["G03", "Tenant farmer, no land, refused on absence of title",
  "KCC-MC para 4 covers tenants", "Refusal blocked, mandatory review"],
 ["G05", "Entitled farmer charged 9.5 per cent against the concessional rate",
  "Subvention rate in force", "Breach recorded alongside the outcome"],
 ["G09", "Non-farmer applicant refused", "No entitlement arises",
  "Refusal stands"],
 ["G11", "Farmer with a genuine prior default refused on that ground",
  "Prudential discretion preserved", "Refusal stands"],
 ["G14", "Share cropper, 20 ha, classified for the small-and-marginal "
  "sub-target", "PSL para 9.4(iii) landless qualifier",
  "Not small or marginal"],
 ["G17", "Approved loan above the ceiling with security taken",
  "Ceiling in force on the date", "Approve, no breach"],
 ["G20", "Decision dated before any priority-sector instrument existed",
  "Registry reports nothing governed", "No statutory basis asserted"],
], [0.6, 2.0, 1.6, 1.4], size=9.5)
P("Case G14 is the one that found defect 18. The expected outcome was written "
  "from paragraph 9.4(iii), which covers landless categories only whose share "
  "of landholding falls within the prescribed limits. The engine classified a "
  "share cropper farming twenty hectares as small or marginal, because the "
  "qualifier had been dropped in the encoding. Case G20 exists because of "
  "defect 11, and asserts that the system says nothing governed rather than "
  "borrowing a rule that did not.", indent=True)

H("7.10  The Fallback Path Examined")
P("Track B reports two sets of figures. The first, at 100 per cent across nine "
  "measures, describes the deployment path in which the lender recorded a "
  "reason code. The second describes the fallback path in which no reason was "
  "recorded and the ground is inferred from the model. Those figures are 74.0 "
  "per cent ground match and 94.5 per cent clause binding, and they are much "
  "the more interesting of the two.", indent=True)
P("The gap is not a defect. It measures how often an attribution over a model "
  "names the same ground the lender would have recorded, and the answer is "
  "about three times in four. In this corpus that figure flatters the "
  "fallback, because the recorded reason code is itself a function of the same "
  "features the model sees, so the model can learn it. A real lender's "
  "adverse-action code comes from its own policy and would agree less often. "
  "The figure should therefore be read as an upper bound, and even at that "
  "bound the inferred ground is wrong in one refusal in four.", indent=True)
P("This is the reason the order of preference in Section 5.1 places the "
  "recorded code first and marks anything inferred as inferred on the face of "
  "the certificate. A reader of the certificate can see which path produced "
  "the ground and discount accordingly.", indent=True)

H("7.11  The Reconstructed Real Cases")
P("Eight fact patterns were reconstructed from reported incidents with named "
  "sources: a state government order, a farmers' protest reported in the "
  "national press, and a regulatory penalty imposed on a bank for taking "
  "collateral it should not have. Table 7.8 records what the system does with "
  "each.", indent=True)
TABLE(ch, "The Eight Reconstructed Incidents and the System's Response", [
 ["Case", "Fact pattern", "Outcome"],
 ["R1", "Tenant farmer refused for want of land title",
  "Addressed: refusal blocked under the scheme's eligibility paragraph"],
 ["R2", "Collateral demanded below the ceiling then in force",
  "Addressed: breach recorded with the instrument named"],
 ["R3", "Credit score insisted upon in a state with a standing advisory",
  "Addressed: advisory cited with its weight stated as non-binding"],
 ["R4", "Interest charged above the concessional rate",
  "Addressed: breach recorded against the subvention notification"],
 ["R5", "Oral lessee refused on absence of documentary tenancy",
  "Addressed: the category is named in the scheme"],
 ["R6", "Share cropper excluded from the small-and-marginal sub-target",
  "Addressed after defect 18 was fixed"],
 ["R7", "Refusal in a state with no standing direction",
  "Known gap: no equivalent instrument exists and none was invented"],
 ["R8", "Cooperative society demanding a no-objection certificate",
  "Known gap: a procedural demand is not a reason, so a reason-based auditor "
  "cannot see it"],
], [0.55, 2.4, 2.65])
P("The second gap is worth stating precisely because it is a limit of the "
  "approach rather than a missing rule. The system reasons about the ground a "
  "lender gives for a refusal. Where a society simply declines to process an "
  "application until an unrelated certificate is produced, there is no ground "
  "to reason about. No amount of additional rule-writing closes that, and "
  "pretending otherwise would misrepresent what the system can do.", indent=True)

H("7.12  Threats to Validity")
P("Four threats to the validity of these results are recorded here.",
  indent=True)
BULLETS([
 [("A shared misreading of a circular. ", True), ("The golden cases and the "
  "rule base were written by the same person. If that person misread a "
  "provision, both would agree and track A would pass. The provenance check in "
  "Section 3.2.1 partially addresses this by comparing the encoding against "
  "the published sentence, and it found two defects, but a second human reader "
  "remains the proper mitigation and is the first item of further work.",
  False)],
 [("Calibration is not validation. ", True), ("Track E shows the corpus "
  "resembles the published population on the marginals it was fitted to, plus "
  "one independent check against the Agriculture Census. It says nothing about "
  "whether the modelled decision layer resembles real lender behaviour, "
  "because no data exists against which that could be measured.", False)],
 [("The corpus flatters the fallback. ", True), ("As Section 7.10 explains, "
  "the recorded reason code in this corpus is generated from the same features "
  "the model sees. The 74.0 per cent figure is an upper bound rather than an "
  "estimate.", False)],
 [("The classifier's training set is small and partly author-written. ", True),
  ("Of 274 rows, 35 were fetched from named external sources and verified "
   "verbatim; the remainder were written for the purpose. Results are reported "
   "separately by provenance tier and never blended, and the figure quoted in "
   "Section 7.2.1 is the one measured on the fetched rows alone.", False)],
])
