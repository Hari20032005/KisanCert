"""KisanCert -- end-to-end audit orchestrator.

Combines the neural risk model (L1), the symbolic entitlement engine (L2) and
the constraint gate (L3) into one audit() call returning everything the
certificate layer needs, including the real instrument citation behind the
controlling clause.

On the ground for a refusal
---------------------------
The system tests the ground on which a lender refused an application against
the provision governing that ground, so the quality of that ground decides the
quality of the legal conclusion. There are two ways to obtain it and they are
not equally good.

  recorded_reason_code -- the lender's own recorded adverse-action reason.
      This is what a deployment should supply, and it is what the engine
      prefers. The conclusion then rests on the lender's own statement of why
      it refused.

  classified_from_text -- the lender recorded its reason as free text rather
      than as a code the exact-string map knows ("patta not available"), and a
      text classifier read a ground from it with a confidence at or above a
      floor chosen from held-out data. Always ground_inferred, because the
      lender recorded words, not a category. Below the floor the classifier
      abstains and the text passes through exactly as it did before the
      classifier existed. See src/model/reason_classifier.py for what the
      training data is, and is not.

  model_attribution -- the feature with the largest positive contribution in
      the risk model, used only where no reason code is available. This is a
      convenience. The evaluation harness measures how often it names the ground
      the lender recorded: 74.0% (248/335) on the evaluation corpus, which is an
      upper bound, because there the recorded reason is a function of the same
      features the model sees. Any outcome derived this way is marked
      ground_inferred, and that marking is carried onto the certificate so a
      reader can discount it.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import date
from typing import Optional

from src.model.reason_classifier import ReasonClassifier
from src.model.train import RiskModel
from src.rules.engine import EntitlementEngine
from src.gate.gating import apply_gate

COLLATERAL_FREE_CEILING = 200_000        # [COLL-24] from 01-01-2025
COLLATERAL_FREE_CEILING_PRE_2025 = 160_000   # [COLL-19]

#: The collateral-free ceiling each circular set, keyed by instrument tag. The
#: clause detail on a certificate has to quote the ceiling that governed *that*
#: decision, not the current one, so this cannot be a single constant.
#:
#: Declared here and bound to the rule base by
#: test_collateral_ceilings_match_the_rule_base, so the two cannot drift. An
#: unmapped COLL instrument produces "no detail recorded" rather than a wrong
#: threshold -- the failure mode this table exists to prevent.
COLLATERAL_CEILING_BY_TAG = {
    "COLL-10": 100_000,     # RPCD.PLFS.BC.No.85/05.04.02/2009-10
    "COLL-19": 160_000,     # RBI/2018-19/118
    "COLL-24": 200_000,     # RBI/2024-2025/96
}
MISS_CEILING = 300_000
MISS_ALLIED_CEILING = 200_000
MISS_RATE = 7
PSL_SMF_CEILING_HA = 2.0                 # [PSL-25] para 9.4
ACRES_PER_HECTARE = 2.47105
DTI_CEILING = 0.60

#: Adverse-action reason codes a lender may record, mapped to the fact the rule
#: base reasons over. Raw fact names are accepted unchanged, so a lender already
#: using the same vocabulary needs no mapping at all.
REASON_CODE_MAP = {
    # credit-history grounds
    "low_credit_score": "credit_score",
    "insufficient_credit_history": "credit_score",
    "thin_file": "credit_score",
    "bureau_score_below_cutoff": "credit_score",
    "cibil_score": "credit_score",
    # land / title grounds
    "no_land_title": "landholding",
    "insufficient_landholding": "landholding",
    "land_records_unavailable": "landholding",
    "no_land_ownership_proof": "landholding",
    # income and obligation grounds
    "insufficient_income": "annual_income",
    "income_not_verified": "annual_income",
    "existing_obligations": "existing_emi",
    "high_debt_burden": "existing_emi",
    # repayment history
    "prior_default": "prior_default",
    "adverse_repayment_history": "prior_default",
    # exposure
    "loan_amount_above_policy_limit": "loan_amount",
}

#: Reason codes the auditor accepts as already being in the fact vocabulary, so
#: they are taken at face value rather than sent to the text classifier. A code
#: outside this set and outside REASON_CODE_MAP is carried through unchanged and
#: matches no violation rule.
#:
#: This set is NOT the same thing as "grounds a violation rule tests", and one
#: member proves it. No reason code in REASON_CODE_MAP reaches `kcc_registered`,
#: and `kcc_registered/2` appears exactly once in the rule base -- inside
#: `kcc_scheme_loan/1`, as a precondition of MISS interest subvention, which the
#: rule base itself notes "is not a precondition of priority sector entitlement".
#: So a lender that records `kcc_registered` as its ground for refusing a
#: PSL-entitled farmer gets silence: the ground is accepted, no violation rule
#: tests it, and the refusal stands. Whether that refusal is lawful is an open
#: question here, not a settled one -- see README, "What the numbers mean,
#: honestly". It is left unresolved on purpose: writing a violation rule without
#: instrument text behind it is the error this project exists to avoid.
KNOWN_GROUNDS = {"credit_score", "landholding", "annual_income", "existing_emi",
                 "prior_default", "loan_amount", "kcc_registered"}


#: The risk model names its inputs by column; the rule base tests grounds by fact. They
#: differ for exactly one input. Without this, a refusal whose largest driver was
#: landholding reached the rule base as `landholding_acres`, which no rule tests, so the
#: tenant-farmer rule (KCC-MC para 4) could never fire on the model-attribution path while
#: an inferred `credit_score` ground reached its rule and blocked, as a recorded one does.
#: Every other column is passed through unchanged: it is either a ground already
#: (`credit_score`, `prior_default`, ...) or one no rule tests, as before. Aligning the two
#: names changes no figure the evaluation reports (B2 is identical) and cannot create a
#: refusal: an inferred ground, like a recorded one, can only escalate a refusal to review.
MODEL_FEATURE_TO_GROUND = {"landholding_acres": "landholding"}


def compute_dti(app: dict) -> float:
    income = max(int(app.get("annual_income", 1)), 1)
    return round((int(app.get("existing_emi", 0)) * 12
                  + int(app.get("loan_amount", 0)) * 0.10) / income, 3)


#: Where a ground can come from, best first. A rank, not a score: a higher source is
#: always preferred and is never overridden by a lower one. Free text is read only
#: where no recorded code matched, and the risk model is consulted only where the
#: lender recorded nothing at all.
GROUND_SOURCE_RANK = {
    "recorded_reason_code": 3,
    "classified_from_text": 2,
    "model_attribution": 1,
    "none": 0,
}


def resolve_ground(deny_reason_code: Optional[str],
                   model_top_driver: Optional[str],
                   classifier: Optional[ReasonClassifier] = None,
                   trace: Optional[dict] = None
                   ) -> tuple[Optional[str], str, bool]:
    """Return (ground, source, inferred).

    In order of preference:

    1. A recorded reason code the exact-string map (or the fact vocabulary)
       recognises. This always wins.
    2. The lender's free text, read by `classifier` -- but only where the
       classifier clears its confidence floor. Marked inferred.
    3. Where the classifier abstains, or none is supplied, an unrecognised code
       passes through unchanged, as before: the rule base matches nothing and the
       refusal stands. Abstention never falls through to model attribution,
       because the lender did record a reason.
    4. Model attribution, only where no reason was recorded. Marked inferred.

    `trace`, when given, receives the classifier's verdict under "classification"
    when (and only when) it was acted on, so the caller can say how confident it
    was without this function changing its return shape.
    """
    if deny_reason_code:
        code = str(deny_reason_code).strip().lower()
        if code in REASON_CODE_MAP or code in KNOWN_GROUNDS:
            return REASON_CODE_MAP.get(code, code), "recorded_reason_code", False
        if classifier is not None:
            verdict = classifier.classify(str(deny_reason_code))
            if verdict.ground is not None:
                if trace is not None:
                    trace["classification"] = verdict
                return verdict.ground, "classified_from_text", True
        return code, "recorded_reason_code", False
    if model_top_driver:
        return (MODEL_FEATURE_TO_GROUND.get(model_top_driver, model_top_driver),
                "model_attribution", True)
    return None, "none", False


#: Grounds whose truth can be checked against the application itself, and the
#: test that contradicts each one. A ground the applicant's own file refutes is
#: not evidence of bad faith on its own -- data entry is imperfect, and a
#: lender may hold information this record does not carry -- but it is the one
#: thing about a recorded ground that the auditor *can* check, and a reader of
#: the certificate is entitled to know it did not hold up.
GROUND_SUPPORT_TESTS = {
    "prior_default": (
        lambda a: int(a.get("prior_default", 0)) == 1,
        "recorded as a prior default, but prior_default = 0 on the application"),
    "credit_score": (
        lambda a: int(a.get("credit_score", 0)) < 600,
        "recorded as a credit-score ground, but the score is at or above the "
        "lender's own 600 cutoff"),
    "existing_emi": (
        lambda a: compute_dti(a) > DTI_CEILING,
        f"recorded as an obligations ground, but debt-to-income is at or below "
        f"the {DTI_CEILING} appraisal ceiling"),
    "annual_income": (
        lambda a: compute_dti(a) > DTI_CEILING,
        f"recorded as an income ground, but debt-to-income is at or below the "
        f"{DTI_CEILING} appraisal ceiling"),
}


def check_ground_support(app: dict, ground: Optional[str],
                         decision: str, source: str = "recorded_reason_code"
                         ) -> tuple[Optional[bool], str]:
    """Is the recorded ground borne out by the application's own data?

    Returns (supported, note). `supported` is None where the ground is not one
    this function can test -- most grounds, including landholding, are about
    what the lender required rather than about a value on the form.

    This does not decide anything. The gate is untouched and an unsupported
    ground does not make a refusal unlawful: that is a question for a grievance
    officer, not for an auditor, and a lender may hold information this record
    does not carry. What it does is stop the certificate from passing over in
    silence a ground the applicant's own file refutes.
    """
    if decision != "deny" or not ground:
        return None, ""
    test = GROUND_SUPPORT_TESTS.get(ground)
    if test is None:
        return None, f"the ground {ground!r} is not one the application data can test"
    holds, contradiction = test
    if holds(app):
        return True, f"the application data bears out the ground {ground!r}"
    if source == "classified_from_text":
        # The lender did not record a category; a classifier read one from its
        # words. A certificate must not say "recorded as" about that.
        contradiction = contradiction.replace(
            "recorded as", "read from the reason text as", 1)
    return False, contradiction


def acres_to_hectares(acres: float) -> float:
    return round(float(acres) / ACRES_PER_HECTARE, 4)


def _no_detail(clause: str) -> dict:
    """Used where no predicate-level detail is recorded for a provision.

    Saying so is the point. The earlier code fell through to a credit-score
    predicate for anything it did not recognise, so adding an instrument
    silently put "credit_score < 600 (lender credit policy)" on the certificate
    of a farmer whose decision turned on a priority-sector provision. A
    certificate must never state a test that was not the test applied.
    """
    return {"predicate": f"no predicate-level detail is recorded for {clause}",
            "observed": None, "threshold": None, "margin": None}


def clause_detail(app: dict, clause: str) -> dict:
    """Clause-specific predicate, observed value, threshold and margin.

    Dispatch is on the clause family -- the part of the identifier after the
    instrument tag -- rather than on whole clause ids, so a new version of a
    rule inherits its family's detail instead of falling through. Where a
    family genuinely has no detail, that is stated rather than substituted.
    """
    tag, _, _rest = clause.partition("/")
    dti = compute_dti(app)
    loan = int(app.get("loan_amount", 0))
    score = int(app.get("credit_score", 0))
    acres = float(app.get("landholding_acres", 0.0))

    if clause == "PRUDENTIAL/repayment-capacity":
        if int(app.get("prior_default", 0)) == 1:
            return {"predicate": "prior_default = 1", "observed": 1,
                    "threshold": 0, "margin": 1}
        return {"predicate": f"debt_to_income > {DTI_CEILING}", "observed": dti,
                "threshold": DTI_CEILING, "margin": round(dti - DTI_CEILING, 3)}

    if clause == "REGISTRY/no-instrument-in-force":
        return {"predicate": ("no instrument in the registry was in force on the "
                              "decision date for the governing rule family; no "
                              "statutory basis is asserted"),
                "observed": None, "threshold": None, "margin": None}

    if clause.endswith("/collateral-demand"):
        ceiling = COLLATERAL_CEILING_BY_TAG.get(tag)
        if ceiling is None:
            return _no_detail(clause)
        return {"predicate": f"collateral demanded while loan_amount <= {ceiling}",
                "observed": loan, "threshold": ceiling, "margin": ceiling - loan}

    if clause.endswith("/collateral-free-limit"):
        ceiling = COLLATERAL_CEILING_BY_TAG.get(tag)
        if ceiling is None:
            return _no_detail(clause)
        return {"predicate": f"agricultural loan_amount <= {ceiling} "
                             f"(collateral-free ceiling)",
                "observed": loan, "threshold": ceiling, "margin": ceiling - loan}

    if clause.endswith("/no-credit-score-denial"):
        return {"predicate": "entitled farmer denied on a credit-score ground",
                "observed": score, "threshold": None, "margin": None}

    if clause.endswith("/eligibility") or clause == "KCC-MC/4":
        # Eligibility turns on the applicant's category, not on a number, so
        # there is no threshold to quote. The earlier code reported
        # "0 against 0 - margin 0", which reads as a test that was applied and
        # was not.
        return {"predicate": f"category {app.get('farmer_category', 'unknown')} is "
                             f"covered by the scheme, which extends eligibility to "
                             f"tenant farmers, oral lessees and share croppers; "
                             f"landholding is not a condition",
                "observed": f"{acres} acres", "threshold": None, "margin": None}

    if clause.endswith("/rate-overcharge"):
        rate = float(app.get("rate_charged", MISS_RATE))
        return {"predicate": f"rate_charged > {MISS_RATE}% concessional rate",
                "observed": rate, "threshold": MISS_RATE,
                "margin": round(rate - MISS_RATE, 2)}

    if clause.endswith("/subvention-rate"):
        return {"predicate": f"KCC-linked loan within the subvention ceiling, "
                             f"concessional rate {MISS_RATE}%",
                "observed": loan, "threshold": MISS_CEILING,
                "margin": MISS_CEILING - loan}

    # Priority-sector farm credit: PSL-16/farm-credit, PSL-20/farm-credit and
    # PSL-25/9.1(A)(v) are three versions of one rule.
    if clause.endswith("/farm-credit") or clause.endswith("/9.1(A)(v)"):
        return {"predicate": "priority-sector farm credit to an individual farmer",
                "observed": loan, "threshold": None, "margin": None}

    # Small and marginal farmer: PSL-16/smf, PSL-20/smf and PSL-25/9.4.
    if clause.endswith("/smf") or clause.endswith("/9.4"):
        ha = acres_to_hectares(acres)
        return {"predicate": f"landholding <= {PSL_SMF_CEILING_HA} ha "
                             f"(small and marginal farmer)",
                "observed": ha, "threshold": PSL_SMF_CEILING_HA,
                "margin": round(PSL_SMF_CEILING_HA - ha, 4)}

    if clause == "RETAIL/creditworthiness":
        return {"predicate": "credit_score < 600 (lender credit policy)",
                "observed": score, "threshold": 600, "margin": 600 - score}

    return _no_detail(clause)


@dataclass
class AuditResult:
    app_id: str
    decision_date: str
    # L1 neural
    p_default: float
    bank_decision: str
    decision_source: str             # lender_supplied | model_simulated
    model_top_driver: str
    # ground for the refusal
    ground: Optional[str]
    ground_source: str               # recorded_reason_code | classified_from_text | model_attribution | none
    ground_inferred: bool
    # L2 symbolic
    kcc_eligible: bool
    kcc_scheme_loan: bool
    psl_entitled: bool
    collateral_free: bool
    subvention_eligible: bool
    small_or_marginal: bool
    marginal_farmer: bool
    small_farmer: bool
    landholding_hectares: float
    effective_rate: Optional[int]
    lawful_decision: str
    controlling_clause: str
    citation: str
    citation_date: str
    authority_weight: str
    source_status: str
    law_as_at: str
    governing_clauses: dict = field(default_factory=dict)
    unlawful_denial: bool = False
    violations: list = field(default_factory=list)
    trace: list = field(default_factory=list)
    # L3 gate
    final_decision: str = ""
    gated: bool = False
    redressal_channel: str = ""
    gate_rationale: str = ""
    #: Is the recorded ground borne out by the application's own data?
    #: True / False / None where the data cannot test it.
    ground_supported: Optional[bool] = None
    ground_support_note: str = ""
    #: The code the lender actually wrote, before it was mapped onto the fact
    #: vocabulary the rules reason over. A grievance officer wants the bank's
    #: own words, not our internal name for them.
    recorded_reason_code: str = ""
    # clause detail
    predicate: str = ""
    observed: object = None
    threshold: object = None
    margin: object = None

    def to_dict(self) -> dict:
        return asdict(self)


class KisanCert:
    def __init__(self, reason_classifier="auto"):
        """reason_classifier: "auto" loads models/reason_classifier.joblib if it has
        been trained and otherwise runs without one; None disables free-text
        classification; or pass a ReasonClassifier."""
        self.model = RiskModel()
        self.engine = EntitlementEngine()
        self.reason_classifier = (ReasonClassifier.load()
                                  if reason_classifier == "auto" else reason_classifier)

    def audit(self, app: dict, app_id: str = "app",
              bank_decision: Optional[str] = None,
              deny_reason_code: Optional[str] = None,
              decision_date: Optional[str] = None) -> AuditResult:
        """Audit one lending decision.

        bank_decision     the lender's actual decision. Where it is not supplied
                          the bundled risk model stands in for the lender's
                          engine, which is what the prototype does by default.
        deny_reason_code  the lender's recorded reason for a refusal. Strongly
                          preferred; where absent the model's leading
                          contribution is used and the result is marked
                          ground_inferred.
        decision_date     the date the decision was taken, in ISO form. The
                          rules are applied as they stood on that date.
        """
        on_date = decision_date or date.today().isoformat()

        pred = self.model.predict(app)
        if bank_decision:
            decision, decision_source = bank_decision, "lender_supplied"
        else:
            decision, decision_source = pred["decision"], "model_simulated"

        trace: dict = {}
        ground, ground_source, inferred = resolve_ground(
            deny_reason_code, pred["top_driver"] if decision == "deny" else None,
            classifier=self.reason_classifier if decision == "deny" else None,
            trace=trace)

        eng_app = dict(app, dti=compute_dti(app))
        ent = self.engine.evaluate(
            eng_app, bank_decision=decision,
            deny_driver=ground if decision == "deny" else None,
            decision_date=on_date)

        supported, support_note = check_ground_support(app, ground, decision,
                                                       ground_source)
        verdict = trace.get("classification")
        if verdict is not None:
            # The signed record already carries this free-text field, so how the
            # ground was obtained goes here rather than into a new payload field.
            support_note = (support_note + "; " if support_note else "") + (
                f"ground read from the lender's own words by a text classifier "
                f"(probability {verdict.confidence:.2f}, floor "
                f"{self.reason_classifier.floor:.2f}); the lender did not record "
                f"this category")

        gate = apply_gate(decision, ent.lawful_decision,
                          ent.unlawful_denial, ent.controlling_clause)
        detail = clause_detail(app, ent.controlling_clause)

        return AuditResult(
            app_id=app_id,
            decision_date=on_date,
            p_default=pred["p_default"], bank_decision=decision,
            decision_source=decision_source,
            model_top_driver=pred["top_driver"],
            ground=ground, ground_source=ground_source, ground_inferred=inferred,
            ground_supported=supported, ground_support_note=support_note,
            recorded_reason_code=(str(deny_reason_code)
                                  if deny_reason_code and decision == "deny" else ""),
            kcc_eligible=ent.kcc_eligible, kcc_scheme_loan=ent.kcc_scheme_loan,
            psl_entitled=ent.psl_entitled,
            collateral_free=ent.collateral_free,
            subvention_eligible=ent.subvention_eligible,
            small_or_marginal=ent.small_or_marginal,
            marginal_farmer=ent.marginal_farmer, small_farmer=ent.small_farmer,
            landholding_hectares=acres_to_hectares(app.get("landholding_acres", 0.0)),
            effective_rate=ent.effective_rate,
            lawful_decision=ent.lawful_decision,
            controlling_clause=ent.controlling_clause,
            citation=ent.citation, citation_date=ent.citation_date,
            authority_weight=ent.authority_weight,
            source_status=ent.source_status,
            law_as_at=ent.law_as_at,
            governing_clauses=ent.governing_clauses,
            unlawful_denial=ent.unlawful_denial,
            violations=[{"clause": v.clause, "description": v.description,
                         "citation": v.citation, "weight": v.weight,
                         "source_status": v.source_status}
                        for v in ent.violations],
            trace=ent.trace,
            final_decision=gate.final_decision, gated=gate.gated,
            redressal_channel=gate.redressal_channel,
            gate_rationale=gate.rationale,
            predicate=detail["predicate"], observed=detail["observed"],
            threshold=detail["threshold"], margin=detail["margin"],
        )


if __name__ == "__main__":
    import json
    kc = KisanCert()
    demo = {"occupation": "farmer", "farmer_category": "tenant_farmer",
            "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
            "landholding_acres": 0.0, "state": "Karnataka", "annual_income": 150000,
            "existing_emi": 1000, "loan_amount": 120000, "credit_score": 340,
            "prior_default": 0, "collateral_demanded": 1, "rate_charged": 9.0,
            "repaid_on_time": 1}

    print("With the lender's recorded reason code:")
    r = kc.audit(demo, app_id="KCC-DEMO-RC", bank_decision="deny",
                 deny_reason_code="no_land_title")
    print(json.dumps({k: r.to_dict()[k] for k in
                      ("final_decision", "gated", "controlling_clause", "citation",
                       "ground", "ground_source", "ground_inferred", "law_as_at")},
                     indent=2, default=str))

    print("\nWith no reason code, falling back to model attribution:")
    r2 = kc.audit(demo, app_id="KCC-DEMO-INF", bank_decision="deny")
    print(json.dumps({k: r2.to_dict()[k] for k in
                      ("final_decision", "gated", "controlling_clause",
                       "ground", "ground_source", "ground_inferred")},
                     indent=2, default=str))
