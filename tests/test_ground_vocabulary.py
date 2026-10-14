"""The risk model and the rule base must name a ground the same way.

Where a lender refuses and records no reason, the ground comes from the risk model's
largest SHAP feature. The model names its inputs by column (`landholding_acres`); the
rule base tests grounds by fact (`landholding`). They differed for one input, so a
refusal whose largest driver was landholding reached the rule base as a ground no rule
tests, and the tenant-farmer rule (KCC-MC para 4) could never fire on the fallback
path -- while an inferred `credit_score` ground reached its rule and blocked, exactly
as a recorded one does. Measured on the 5,000-row corpus with the locally trained model:
of 118 refusals recorded as `landholding` the fallback named it for none before, and for 8
once the names are aligned. The exact count moves with the XGBoost build, so no test here
depends on what the model happens to learn: where a test needs the model to name
landholding, it says so (`model_names_landholding`).

The mapping changes nothing that the evaluation measures (B2 is identical to the digit)
and nothing on the deployment path, where the lender's recorded reason is used. It can
only escalate a refusal to review, never create one, like every other ground.
"""
import pytest

from src.pipeline import (KNOWN_GROUNDS, MODEL_FEATURE_TO_GROUND, KisanCert,
                          resolve_ground)

#: KCC000294 from the generated corpus, verbatim: a tenant farmer in Karnataka, no
#: land in his own name, a clean file (score 627, no default, debt-to-income well under
#: the 0.60 ceiling), refused with no reason recorded. The risk model's largest
#: contribution for this applicant is `landholding_acres`.
KCC000294 = {
    "occupation": "farmer", "farmer_category": "tenant_farmer", "kcc_registered": 1,
    "activity": "crop_production", "crop": "cotton", "landholding_acres": 0.0,
    "state": "Karnataka", "annual_income": 68189, "existing_emi": 409,
    "loan_amount": 53322, "credit_score": 627, "prior_default": 0,
    "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1,
}
DATE = "2023-11-09"


@pytest.fixture(scope="module")
def kc():
    # No text classifier: this is the no-reason-recorded path, which it never touches.
    return KisanCert(reason_classifier=None)


@pytest.fixture
def model_names_landholding(kc, monkeypatch):
    """The risk model's largest contribution is landholding_acres, whatever else it says.

    In the author's trained model that is what it returns for KCC000294. A retrained
    model, or another XGBoost build, can differ, so the test pins the situation instead
    of depending on it: everything downstream of the model's answer is the real code.
    """
    real = kc.model.predict
    monkeypatch.setattr(kc.model, "predict",
                        lambda app: dict(real(app), top_driver="landholding_acres"))


def test_the_model_feature_that_is_a_ground_is_translated():
    assert MODEL_FEATURE_TO_GROUND == {"landholding_acres": "landholding"}
    assert resolve_ground(None, "landholding_acres") == ("landholding", "model_attribution", True)


def test_every_feature_the_model_can_name_either_is_a_ground_or_passes_through_unchanged(kc):
    """No feature may be silently renamed into the wrong ground."""
    for feature in kc.model.features:
        ground, source, inferred = resolve_ground(None, feature)
        assert (source, inferred) == ("model_attribution", True)
        if feature in MODEL_FEATURE_TO_GROUND:
            assert ground == MODEL_FEATURE_TO_GROUND[feature] and ground in KNOWN_GROUNDS
        else:
            assert ground == feature        # exactly as before: a ground, or one no rule tests


def test_the_translation_reaches_the_rule_that_protects_the_tenant_farmer(kc, model_names_landholding):
    """The case that exposed it: refused, no reason recorded, tenant farmer, clean file."""
    r = kc.audit(KCC000294, app_id="KCC000294", bank_decision="deny", decision_date=DATE)
    assert (r.ground, r.ground_source, r.ground_inferred) == ("landholding", "model_attribution", True)
    assert r.controlling_clause == "KCC-MC/4"
    assert "KCC-MC/4" in {v["clause"] for v in r.violations}
    assert (r.final_decision, r.gated) == ("mandatory_review", True)
    # the raw model feature is still what the certificate records as the model's driver
    assert r.model_top_driver == "landholding_acres"


def test_it_behaves_exactly_as_a_recorded_landholding_ground_does(kc, model_names_landholding):
    inferred = kc.audit(KCC000294, app_id="a", bank_decision="deny", decision_date=DATE)
    recorded = kc.audit(KCC000294, app_id="b", bank_decision="deny",
                        deny_reason_code="no_land_title", decision_date=DATE)
    assert (inferred.controlling_clause, inferred.final_decision, inferred.gated) == \
           (recorded.controlling_clause, recorded.final_decision, recorded.gated)
    # ...but it is marked inferred and the lender's own code is not
    assert inferred.ground_inferred and not recorded.ground_inferred


def test_a_recorded_reason_still_beats_the_model(kc):
    r = kc.audit(KCC000294, app_id="c", bank_decision="deny",
                 deny_reason_code="low_credit_score", decision_date=DATE)
    assert (r.ground, r.ground_source, r.ground_inferred) == ("credit_score", "recorded_reason_code", False)


def test_an_approval_is_never_touched_by_it(kc):
    """The gate stays one-directional: the ground is only ever read for a refusal."""
    r = kc.audit(KCC000294, app_id="d", bank_decision="approve", decision_date=DATE)
    assert r.final_decision == "approve" and not r.gated and r.ground is None


def test_a_genuine_prudential_refusal_is_still_left_standing(kc, model_names_landholding):
    """A prior default is a lawful ground; an inferred landholding ground must not
    override it (rule V2 carries \\+ bad_repayment_capacity)."""
    r = kc.audit(dict(KCC000294, prior_default=1, repaid_on_time=0), app_id="e",
                 bank_decision="deny", decision_date=DATE)
    assert r.final_decision == "deny" and not r.gated
    assert r.controlling_clause == "PRUDENTIAL/repayment-capacity"
