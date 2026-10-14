"""KisanCert test suite.

Run:  python3 -m pytest
"""
import json

import pytest

from src.data.augment import (generate, MISS_CEILING, MISS_ALLIED_CEILING,
                              PSL_SMF_CEILING_HA, hectares, collateral_ceiling,
                              active_clause, in_force, calibration_report,
                              smf_share)
from src.data import real_sources as rs
from src.rules.engine import EntitlementEngine, FAMILIES
from src.gate.gating import apply_gate
from src.cert.certificate import CertificateAuthority, _PAYLOAD_FIELDS
from src.cert.verify import verify_certificate, verify_chain
from src.pipeline import compute_dti, resolve_ground, acres_to_hectares, REASON_CODE_MAP
from eval.golden_cases import GOLDEN_CASES, GOLDEN_DATE

TEST_DATE = GOLDEN_DATE

#: A plain priority-sector-entitled owner cultivator with nothing prudential
#: against it. Used to walk the registry's date boundaries.
_BASE_APP = {
    "occupation": "farmer", "farmer_category": "owner_cultivator",
    "kcc_registered": 1, "activity": "crop_production", "crop": "wheat",
    "landholding_acres": 2.0, "loan_amount": 120_000, "credit_score": 540,
    "prior_default": 0, "dti": 0.2, "collateral_demanded": 0,
    "rate_charged": 7.0, "repaid_on_time": 1, "state": "Punjab",
}


# ---- data generator -------------------------------------------------------
def test_generator_ground_truth_consistency():
    for r in generate(400, seed=1):
        if r.gt_psl_entitled:
            # Priority sector classification needs a farmer in an agricultural
            # activity. It does NOT need a KCC, and it has no amount ceiling.
            assert r.occupation == "farmer"
        if r.gt_subvention_eligible:
            assert r.kcc_registered == 1
            # Some financial year's MISS notification must have been in force.
            assert active_clause("subvention", r.decision_date) is not None
            ceiling = (MISS_ALLIED_CEILING
                       if r.activity in ("animal_husbandry", "fisheries")
                       else MISS_CEILING)
            assert r.loan_amount <= ceiling
        # The collateral-free protection is agricultural only, and applies at
        # the ceiling in force on the row's own decision date.
        ceiling = collateral_ceiling(r.decision_date)
        assert r.gt_collateral_free == int(
            r.occupation == "farmer" and r.farmer_category != "none"
            and ceiling is not None and r.loan_amount <= ceiling)


def test_generator_covers_all_clauses():
    rows = generate(4000, seed=3)
    clauses = {r.gt_controlling_clause for r in rows}
    for expected in ("KCC-MC/4", "COLL-19/collateral-demand",
                     "COLL-24/collateral-demand",
                     "KA-ADV/no-credit-score-denial", "MH-ADV/no-credit-score-denial",
                     "PRUDENTIAL/repayment-capacity", "PSL-20/farm-credit",
                     "PSL-25/9.1(A)(v)", "RETAIL/creditworthiness"):
        assert expected in clauses, expected


def test_generator_exercises_the_rate_overcharge_rule():
    """A rate breach attaches to a granted loan, so it is not a controlling
    clause on a refusal. It still has to be present for violation V4 to fire."""
    overcharged = [r for r in generate(4000, seed=3)
                   if r.gt_subvention_eligible and r.rate_charged > 7]
    assert len(overcharged) > 50, len(overcharged)
    assert all(r.bank_decision == "approve" for r in overcharged)


def test_generator_spans_the_registry_in_time():
    """The corpus must exercise supersession, not sit on one date."""
    rows = generate(2000, seed=11)
    clauses = {r.gt_controlling_clause for r in rows}
    # both sides of the 01-01-2025 collateral ceiling change
    assert {"COLL-19/collateral-demand", "COLL-24/collateral-demand"} <= clauses
    # both sides of the 01-04-2025 PSL supersession
    assert {"PSL-20/farm-credit", "PSL-25/9.1(A)(v)"} <= clauses
    dates = sorted(r.decision_date for r in rows)
    assert dates[0] < "2020-01-01" and dates[-1] > "2027-01-01"


# ---- calibration against the published marginals --------------------------
def test_corpus_reproduces_published_size_class_distribution():
    """NSS 77 Statement 1.3.1: the corpus must match the survey's shape."""
    for row in calibration_report(generate(6000, seed=7)):
        if row["n"] < 50:                      # the top classes are tiny
            continue
        assert abs(row["share_corpus"] - row["share_published"]) < 0.02, row


def test_corpus_reproduces_published_access_gradient():
    """NSS 77 Statement 5.8: the fitted score must recover institutional share."""
    for row in calibration_report(generate(6000, seed=7)):
        if row["n"] < 50:
            continue
        assert abs(row["access_corpus"] - row["access_published"]) < 0.03, row


def test_corpus_reproduces_published_mean_loan():
    """NSS 77 Statement 5.7: mean outstanding loan, within 15% per size class."""
    for row in calibration_report(generate(6000, seed=7)):
        if row["n"] < 50:
            continue
        rel = abs(row["loan_corpus"] - row["loan_published"]) / row["loan_published"]
        assert rel < 0.15, row


def test_corpus_small_marginal_share_matches_agriculture_census():
    """Independent check: Agriculture Census 2015-16 puts small+marginal at 86.07%."""
    got = smf_share(generate(6000, seed=7))
    assert abs(got - rs.agcensus_small_marginal_share()) < 0.05, got


def test_access_gradient_is_monotone_where_the_survey_says_it_is():
    """The exclusion the system exists to catch is present in the corpus."""
    rows = calibration_report(generate(6000, seed=7))
    by_class = {r["size_class"]: r for r in rows}
    small = by_class["0.01-0.40"]["access_corpus"]
    large = by_class["4.01-10.00"]["access_corpus"]
    assert large > small, (small, large)


def test_generator_never_worsens_an_approval():
    """The labelled outcome of an approved loan is never a refusal."""
    for r in generate(1000, seed=5):
        if r.bank_decision == "approve":
            assert r.gt_final_decision == "approve"


# ---- symbolic engine ------------------------------------------------------
@pytest.fixture(scope="module")
def engine():
    return EntitlementEngine()


def _app(**over):
    base = dict(occupation="farmer", farmer_category="owner_cultivator",
                kcc_registered=1, activity="crop_production", crop="paddy",
                landholding_acres=2.0, loan_amount=150000, credit_score=700,
                prior_default=0, dti=0.2, collateral_demanded=0,
                rate_charged=7.0, repaid_on_time=1, state="Karnataka")
    base.update(over)
    return base


@pytest.mark.parametrize("case", GOLDEN_CASES, ids=[c["id"] for c in GOLDEN_CASES])
def test_golden_case(engine, case):
    """Each hand-written case, derived from the RBI instruments, must hold."""
    app = dict(case["app"], dti=compute_dti(case["app"]))
    r = engine.evaluate(app, bank_decision=case["bank_decision"],
                        deny_driver=case.get("deny_driver"),
                        decision_date=case.get("on_date", GOLDEN_DATE))
    assert r.lawful_decision == case["expect"], case["note"]
    assert r.controlling_clause == case["expect_clause"], case["note"]


def test_every_clause_has_a_real_citation(engine):
    """NFR4: no outcome may cite an identifier with no source document."""
    rows = list(engine.prolog.query("clause_instrument(C, _)"))
    assert rows
    for row in rows:
        cite = engine.citation_for(str(row["C"]))
        assert cite.citation != "(uncited)", row["C"]
        assert cite.weight in ("binding", "state_advisory", "lender_policy", "none")
        assert cite.source_status in ("verified", "date_approximate",
                                      "out_of_registry_range")
        # Only the explicit out-of-registry marker may carry no legal weight.
        if cite.weight == "none":
            assert str(row["C"]) == "REGISTRY/no-instrument-in-force"


def test_binding_outranks_state_advisory(engine):
    assert engine._holds(
        "outranks('COLL-24/collateral-demand', 'KA-ADV/no-credit-score-denial')")
    assert engine._holds(
        "outranks('KA-ADV/no-credit-score-denial', 'RETAIL/creditworthiness')")
    assert not engine._holds(
        "outranks('KA-ADV/no-credit-score-denial', 'COLL-24/collateral-demand')")


def test_prudential_ground_is_lender_policy_not_a_statute(engine):
    """A refusal on credit appraisal must not cite an RBI provision."""
    cite = engine.citation_for("PRUDENTIAL/repayment-capacity")
    assert cite.weight == "lender_policy"
    assert "RBI" not in cite.citation


def test_prior_default_is_lawful_deny(engine):
    r = engine.evaluate(_app(prior_default=1), bank_decision="deny",
                        deny_driver="credit_score", decision_date=TEST_DATE)
    assert r.lawful_decision == "deny"
    assert not r.unlawful_denial


def test_allied_subceiling_blocks_subvention(engine):
    r = engine.evaluate(_app(activity="fisheries", loan_amount=250_000),
                        bank_decision="approve", decision_date=TEST_DATE)
    assert r.psl_entitled and not r.subvention_eligible


def test_violations_reported_on_approved_loan(engine):
    r = engine.evaluate(_app(collateral_demanded=1, rate_charged=9.0),
                        bank_decision="approve", decision_date=TEST_DATE)
    got = {v.clause for v in r.violations}
    assert "COLL-24/collateral-demand" in got
    assert "MISS-2526/rate-overcharge" in got


# ---- corrections verified by regression ----------------------------------
def test_psl_entitlement_is_not_capped_at_the_miss_ceiling(engine):
    """PSL-25 para 9.1(A) has no per-borrower ceiling for individual farmers."""
    r = engine.evaluate(_app(loan_amount=600_000), bank_decision="approve",
                        decision_date=TEST_DATE)
    assert r.psl_entitled
    assert not r.subvention_eligible          # above the MISS ceiling


def test_psl_entitlement_does_not_require_a_kcc(engine):
    r = engine.evaluate(_app(kcc_registered=0), bank_decision="approve",
                        decision_date=TEST_DATE)
    assert r.psl_entitled
    assert not r.kcc_scheme_loan
    assert not r.subvention_eligible          # MISS is KCC-linked


def test_smf_threshold_is_two_hectares_not_two_acres(engine):
    """PSL-25 para 9.4: 2 hectares is 4.94 acres."""
    inside = engine.evaluate(_app(landholding_acres=4.5), bank_decision="approve",
                             decision_date=TEST_DATE)
    outside = engine.evaluate(_app(landholding_acres=6.0), bank_decision="approve",
                              decision_date=TEST_DATE)
    assert inside.small_or_marginal
    assert not outside.small_or_marginal
    assert hectares(4.5) <= PSL_SMF_CEILING_HA < hectares(6.0)


def test_marginal_and_small_are_distinguished(engine):
    marginal = engine.evaluate(_app(landholding_acres=2.0), bank_decision="approve",
                               decision_date=TEST_DATE)
    small = engine.evaluate(_app(landholding_acres=4.0), bank_decision="approve",
                            decision_date=TEST_DATE)
    assert marginal.marginal_farmer and not marginal.small_farmer
    assert small.small_farmer and not small.marginal_farmer


def test_collateral_protection_is_agricultural_only(engine):
    r = engine.evaluate(_app(occupation="non_farmer", farmer_category="none",
                             collateral_demanded=1, loan_amount=150_000),
                        bank_decision="approve", decision_date=TEST_DATE)
    assert not r.collateral_free
    assert not any(v.clause.endswith("/collateral-demand") for v in r.violations)


def test_state_advisory_applies_only_in_its_own_state(engine):
    caught = engine.evaluate(_app(state="Karnataka", credit_score=400),
                             bank_decision="deny", deny_driver="credit_score",
                             decision_date=TEST_DATE)
    free = engine.evaluate(_app(state="Punjab", credit_score=400),
                           bank_decision="deny", deny_driver="credit_score",
                           decision_date=TEST_DATE)
    assert caught.unlawful_denial
    assert not free.unlawful_denial


def test_entitled_farmer_refused_on_a_permitted_ground_is_not_gated(engine):
    """Entitlement classifies the loan; it is not a right to be lent to."""
    r = engine.evaluate(_app(state="Punjab"), bank_decision="deny",
                        deny_driver="annual_income", decision_date=TEST_DATE)
    assert r.lawful_decision == "deny"
    assert not r.unlawful_denial


# ---- law in force on the decision date -----------------------------------
def test_collateral_ceiling_changes_with_the_decision_date(engine):
    app = _app(loan_amount=180_000, collateral_demanded=1)
    before = engine.evaluate(app, bank_decision="approve", decision_date="2024-06-01")
    after = engine.evaluate(app, bank_decision="approve", decision_date="2026-09-01")
    assert not before.collateral_free          # ceiling was Rs 1,60,000
    assert after.collateral_free               # ceiling is Rs 2,00,000
    assert not any(v.clause.endswith("/collateral-demand") for v in before.violations)
    assert "COLL-24/collateral-demand" in {v.clause for v in after.violations}


def test_kcc_directions_2026_take_over_on_the_first_of_january(engine):
    assert engine.governing_clauses("2026-12-31")["kcc_eligibility"] == "KCC-MC/4"
    assert engine.governing_clauses("2027-01-01")["kcc_eligibility"] == "KCC-D26/eligibility"


def test_every_family_resolves_to_a_clause_today(engine):
    governing = engine.governing_clauses(TEST_DATE)
    for family in FAMILIES:
        assert family in governing, family


def test_superseded_instruments_are_reported_as_out_of_force(engine):
    rows = {i["tag"]: i for i in engine.instruments_in_force(TEST_DATE)}
    assert rows["COLL-24"]["in_force"] and not rows["COLL-19"]["in_force"]
    assert rows["PSL-25"]["in_force"] and not rows["PSL-20"]["in_force"]
    assert rows["KCC-MC"]["in_force"] and not rows["KCC-D26"]["in_force"]


def test_law_as_at_is_recorded_on_the_result(engine):
    r = engine.evaluate(_app(), bank_decision="approve", decision_date="2025-07-15")
    assert r.law_as_at == "2025-07-15"


# ---- the ground for a refusal --------------------------------------------
def test_recorded_reason_code_beats_model_attribution():
    ground, source, inferred = resolve_ground("no_land_title", "credit_score")
    assert (ground, source, inferred) == ("landholding", "recorded_reason_code", False)


def test_model_attribution_is_marked_inferred():
    ground, source, inferred = resolve_ground(None, "credit_score")
    assert (ground, source, inferred) == ("credit_score", "model_attribution", True)


def test_unmapped_reason_code_passes_through():
    ground, source, inferred = resolve_ground("some_bank_specific_code", None)
    assert ground == "some_bank_specific_code" and not inferred


def test_reason_code_map_targets_known_grounds():
    from src.pipeline import KNOWN_GROUNDS
    for code, ground in REASON_CODE_MAP.items():
        assert ground in KNOWN_GROUNDS, code


def test_acres_to_hectares():
    assert acres_to_hectares(2.47105) == pytest.approx(1.0, abs=1e-3)


# ---- gate -----------------------------------------------------------------
def test_gate_blocks_unlawful_denial():
    g = apply_gate("deny", "mandatory_review", True, "KA-ADV/no-credit-score-denial")
    assert g.final_decision == "mandatory_review" and g.gated


def test_gate_upholds_lawful_denial():
    g = apply_gate("deny", "deny", False, "PRUDENTIAL/repayment-capacity")
    assert g.final_decision == "deny" and not g.gated


def test_gate_never_converts_an_approval_into_a_refusal():
    """A permissive ground never compels a refusal."""
    g = apply_gate("approve", "deny", False, "PRUDENTIAL/repayment-capacity")
    assert g.final_decision == "approve" and not g.gated


def test_gate_gives_a_redressal_channel_for_every_clause(engine):
    for row in engine.prolog.query("clause_instrument(C, _)"):
        g = apply_gate("deny", "deny", False, str(row["C"]))
        assert "cms.rbi.org.in" in g.redressal_channel


# ---- certificate ----------------------------------------------------------
@pytest.fixture(scope="module")
def ca(tmp_path_factory):
    return CertificateAuthority(db_path=str(tmp_path_factory.mktemp("led") / "t.db"))


@pytest.fixture(scope="module")
def audit(engine):
    from src.pipeline import KisanCert
    kc = KisanCert()
    return kc.audit(
        {"occupation": "farmer", "farmer_category": "tenant_farmer",
         "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
         "landholding_acres": 0.0, "state": "Karnataka", "annual_income": 150000,
         "existing_emi": 1000, "loan_amount": 120000, "credit_score": 340,
         "prior_default": 0, "collateral_demanded": 1, "rate_charged": 9.0,
         "repaid_on_time": 1},
        app_id="T-1", bank_decision="deny", deny_reason_code="no_land_title",
        decision_date=TEST_DATE).to_dict()


def test_certificate_verifies(ca, audit):
    cert = ca.issue(audit)
    assert verify_certificate(cert, cert["issuer_pubkey"])["ok"]


def test_certificate_carries_citation(ca, audit):
    cert = ca.issue(audit)
    assert "FIDD" in cert["payload"]["citation"]
    assert cert["payload"]["authority_weight"] == "binding"


def test_certificate_records_the_provenance_of_the_ground(ca, audit):
    """A reader must be able to tell a recorded reason from an inferred one."""
    cert = ca.issue(audit)
    assert cert["payload"]["ground"] == "landholding"
    assert cert["payload"]["ground_source"] == "recorded_reason_code"
    assert cert["payload"]["ground_inferred"] is False
    assert cert["payload"]["law_as_at"] == TEST_DATE


def test_certificate_payload_has_no_missing_fields(ca, audit):
    cert = ca.issue(audit)
    for field in _PAYLOAD_FIELDS:
        assert field in cert["payload"], field


@pytest.mark.parametrize("field", ["final_decision", "controlling_clause", "citation",
                                   "ground_source", "law_as_at", "authority_weight"])
def test_certificate_tamper_detected(ca, audit, field):
    cert = ca.issue(audit)
    cert["payload"][field] = "TAMPERED"
    assert not verify_certificate(cert, cert["issuer_pubkey"])["ok"]


def test_a_browser_round_trip_does_not_look_like_tampering(ca, audit):
    """A certificate re-serialised by a JSON implementation that has one number
    type must still verify.

    `landholding_hectares` is 0.0 for every landless applicant. Python encodes
    that as "0.0" and JavaScript as "0", so the console's own Verify button
    reported untouched certificates as *altered* -- on the flagship case, in
    front of whoever was being shown it. The canonical form folds integral
    floats, so both encodings hash alike.
    """
    cert = ca.issue(audit)
    assert cert["payload"]["landholding_hectares"] == 0.0

    def as_javascript_would(o):
        if isinstance(o, float) and o.is_integer():
            return int(o)
        if isinstance(o, dict):
            return {k: as_javascript_would(v) for k, v in o.items()}
        if isinstance(o, list):
            return [as_javascript_would(v) for v in o]
        return o

    round_tripped = as_javascript_would(cert)
    assert round_tripped["payload"]["landholding_hectares"] == 0
    res = verify_certificate(round_tripped, cert["issuer_pubkey"])
    assert res["ok"], res["reasons"]
    assert res["integrity"] == "intact"

    # And a real edit is still caught through the same round trip.
    round_tripped["payload"]["final_decision"] = "approve"
    assert not verify_certificate(round_tripped, cert["issuer_pubkey"])["ok"]


def test_chain_verifies_and_detects_break(ca, audit):
    for i in range(3):
        ca.issue(dict(audit, app_id=f"CHAIN-{i}"))
    assert verify_chain(ca.db_path)["ok"]

    import sqlite3
    with sqlite3.connect(ca.db_path) as c:
        seq = c.execute("SELECT seq FROM certificates ORDER BY seq DESC LIMIT 1").fetchone()[0]
        payload = json.loads(c.execute(
            "SELECT payload FROM certificates WHERE seq=?", (seq,)).fetchone()[0])
        payload["final_decision"] = "approve"
        c.execute("UPDATE certificates SET payload=? WHERE seq=?",
                  (json.dumps(payload), seq))
    report = verify_chain(ca.db_path)
    assert not report["ok"] and report["problems"]


# ---------------------------------------------------------------------------
# Defect 11: the registry's own date boundaries
#
# Before the fix, the cut in controlling_clause/3 fired on psl_entitled/1 before
# the clause lookup was attempted. Where no priority-sector instrument was in
# force on the decision date the lookup failed with the cut already taken, the
# predicate failed outright, and the wrapper silently substituted the lender's
# own credit policy -- producing a certificate that cited LENDER at
# lender_policy weight while recording psl_entitled: true, and that reported a
# lawful "deny" for an application the lender had approved.
# ---------------------------------------------------------------------------

_BOUNDARY_DATES = [
    "2012-06-01",   # before PSL-16: no priority-sector instrument in force
    "2016-07-07",   # PSL-16 takes effect
    "2019-06-01",   # PSL-16 still governing, COLL-19 now in force
    "2020-09-04",   # PSL-20 takes effect
    "2024-12-31",   # last day of the COLL-19 ceiling
    "2025-01-01",   # COLL-24 raises the ceiling
    "2025-04-01",   # PSL-25 and MISS-2526 take effect
    "2026-12-31",   # last day of the KCC Master Circular
    "2027-01-01",   # KCC Directions 2026 take over
    "2028-06-01",
]


@pytest.mark.parametrize("on_date", _BOUNDARY_DATES)
def test_entitled_farmer_never_cites_lender_policy_as_the_entitlement(engine, on_date):
    """An entitled farmer's controlling clause is never the lender's own policy."""
    app = dict(_BASE_APP)
    for decision in ("approve", "deny"):
        res = engine.evaluate(app, bank_decision=decision,
                              deny_driver="credit_score" if decision == "deny" else None,
                              decision_date=on_date)
        if not res.psl_entitled:
            continue
        assert res.controlling_clause not in ("RETAIL/creditworthiness",
                                              "PRUDENTIAL/repayment-capacity"), (
            f"{on_date}/{decision}: entitled farmer bound to {res.controlling_clause}")


@pytest.mark.parametrize("on_date", _BOUNDARY_DATES)
def test_an_approval_is_never_reported_as_a_lawful_denial(engine, on_date):
    """No date may turn a clean approval into a lawful refusal."""
    res = engine.evaluate(dict(_BASE_APP), bank_decision="approve",
                          decision_date=on_date)
    assert res.lawful_decision != "deny", (
        f"{on_date}: approval reported as lawful deny via {res.controlling_clause}")


@pytest.mark.parametrize("on_date", _BOUNDARY_DATES)
def test_derivation_never_falls_through(engine, on_date):
    """controlling_clause/3 yields a solution at every registry boundary."""
    for decision in ("approve", "deny"):
        engine.evaluate(dict(_BASE_APP), bank_decision=decision,
                        deny_driver="landholding" if decision == "deny" else None,
                        decision_date=on_date)   # raises if the rule base has a gap


def test_out_of_registry_range_is_marked_not_disguised(engine):
    """Before any priority-sector instrument existed, the record says so."""
    res = engine.evaluate(dict(_BASE_APP), bank_decision="approve",
                          decision_date="2012-06-01")
    assert res.psl_entitled
    assert res.controlling_clause == "REGISTRY/no-instrument-in-force"
    assert res.authority_weight == "none"
    assert res.source_status == "out_of_registry_range"
    assert res.lawful_decision == "approve"


def test_pre_2019_collateral_ceiling_resolves_to_an_instrument(engine):
    """The Rs 1,00,000 position is citable, not an uncited constant."""
    app = dict(_BASE_APP, loan_amount=90_000, collateral_demanded=1)
    res = engine.evaluate(app, bank_decision="approve", decision_date="2012-06-01")
    assert res.collateral_free
    clauses = [v.clause for v in res.violations]
    assert "COLL-10/collateral-demand" in clauses
    cite = engine.citation_for("COLL-10/collateral-demand")
    assert "RPCD.PLFS.BC.No.85/05.04.02/2009-10" in cite.citation
    assert cite.weight == "binding"


def test_collateral_protection_is_absent_before_any_circular(engine):
    """Before June 2010 no collateral circular is in force, so none is asserted."""
    app = dict(_BASE_APP, loan_amount=50_000, collateral_demanded=1)
    res = engine.evaluate(app, bank_decision="approve", decision_date="2008-01-01")
    assert not res.collateral_free
    assert not [v for v in res.violations if v.clause.endswith("/collateral-demand")]


def test_every_family_version_resolves_to_a_verified_instrument(engine):
    """Every clause in every rule family names a real instrument with a window."""
    fams = list(engine.prolog.query("clause_family(F, C)"))
    assert fams
    for row in fams:
        cite = engine.citation_for(str(row["C"]))
        assert cite.weight == "binding", (row["F"], row["C"], cite.weight)
        assert cite.citation != "(uncited)"


# ---------------------------------------------------------------------------
# Key rotation and revocation
#
# A certificate is meant to be checked years later by someone who was not there
# when it was issued. That needs the same three things the instrument registry
# needs: an identifier, a validity window, and a status.
# ---------------------------------------------------------------------------
@pytest.fixture
def isolated_ca(tmp_path):
    from src.cert.certificate import CertificateAuthority
    return CertificateAuthority(db_path=str(tmp_path / "ledger.db"),
                                key_dir=str(tmp_path / "keys"))


def _issue(ca, audit, app_id):
    return ca.issue(dict(audit, app_id=app_id))


#: A minimal audit dict, for tests that need certificates but not a pipeline run.
_AUDIT_STUB = {
    "final_decision": "mandatory_review", "bank_decision": "deny",
    "decision_source": "lender_supplied", "controlling_clause": "KCC-MC/4",
    "citation": "Master Circular - Kisan Credit Card (KCC) Scheme",
    "citation_date": "2018-07-04", "authority_weight": "binding",
    "source_status": "verified", "predicate": "test", "observed": 0,
    "threshold": None, "margin": None, "redressal_channel": "Banking Ombudsman",
    "gated": True, "gate_rationale": "test", "ground": "landholding",
    "ground_source": "recorded_reason_code", "ground_inferred": False,
    "decision_date": "2026-09-01", "law_as_at": "2026-09-01",
    "governing_clauses": {}, "kcc_eligible": True, "kcc_scheme_loan": True,
    "psl_entitled": True, "collateral_free": True, "subvention_eligible": True,
    "small_or_marginal": True, "landholding_hectares": 0.0, "effective_rate": 4,
    "unlawful_denial": True, "violations": [], "model_top_driver": "credit_score",
}


def test_certificate_names_the_key_that_signed_it(isolated_ca, audit):
    cert = _issue(isolated_ca, audit, "K1")
    assert cert["payload"]["issuer_key_id"] == isolated_ca.key_id
    # inside the payload, therefore covered by the hash and the signature
    assert "issuer_key_id" in cert["payload"]


def test_key_id_cannot_be_swapped_after_issue(isolated_ca, audit):
    from src.cert.verify import verify_certificate
    cert = _issue(isolated_ca, audit, "K2")
    cert["payload"]["issuer_key_id"] = "someone-elses-key"
    assert not verify_certificate(cert, cert["issuer_pubkey"])["ok"]


def test_rotation_starts_a_new_key_and_keeps_the_old_records_valid(isolated_ca, audit):
    from src.cert.verify import verify_certificate_against_registry as vfy
    db = isolated_ca.db_path
    old_id = isolated_ca.key_id
    before = _issue(isolated_ca, audit, "K3")

    new_id = isolated_ca.rotate_key("scheduled rotation")
    after = _issue(isolated_ca, audit, "K4")

    assert new_id != old_id
    r_before, r_after = vfy(before, db), vfy(after, db)
    assert r_before["ok"] and r_after["ok"]
    assert r_before["key_status"] == "superseded"
    assert r_after["key_status"] == "active"


def test_revocation_reports_without_invalidating(isolated_ca, audit):
    from src.cert.verify import verify_certificate_against_registry as vfy
    db = isolated_ca.db_path
    old_id = isolated_ca.key_id
    cert = _issue(isolated_ca, audit, "K5")

    isolated_ca.revoke_key(old_id, "key compromise, incident INC-2026-07")
    res = vfy(cert, db)

    # The cryptography is untouched: the record is intact and was signed by that
    # key. What changes is what the reader is told about the key.
    assert res["ok"], res["reasons"]
    assert res["key_status"] == "revoked"
    assert any("revoked" in w for w in res["warnings"])
    assert any("INC-2026-07" in w for w in res["warnings"])


def test_revoking_the_active_key_starts_a_replacement(isolated_ca, audit):
    old_id = isolated_ca.key_id
    isolated_ca.revoke_key(old_id, "compromise")
    assert isolated_ca.key_id != old_id
    reg = {k["key_id"]: k["status"] for k in isolated_ca.key_registry()}
    assert reg[old_id] == "revoked"
    assert reg[isolated_ca.key_id] == "active"


def test_revoking_an_unknown_key_is_an_error(isolated_ca):
    with pytest.raises(KeyError):
        isolated_ca.revoke_key("no-such-key", "typo")


def test_chain_verifies_across_a_rotation_and_reports_the_revoked_key(isolated_ca, audit):
    from src.cert.verify import verify_chain
    old_id = isolated_ca.key_id
    for i in range(3):
        _issue(isolated_ca, audit, f"C{i}")
    isolated_ca.rotate_key("scheduled")
    for i in range(3, 6):
        _issue(isolated_ca, audit, f"C{i}")
    isolated_ca.revoke_key(old_id, "compromise")

    report = verify_chain(isolated_ca.db_path)
    assert report["ok"], report["problems"]
    assert report["n_certificates"] == 6
    assert {k["key_id"] for k in report["keys"]} >= {old_id}
    assert any("revoked" in w for w in report["warnings"])


def test_key_registry_records_a_window_for_every_key(isolated_ca, audit):
    _issue(isolated_ca, audit, "R1")
    isolated_ca.rotate_key("scheduled")
    _issue(isolated_ca, audit, "R2")
    reg = isolated_ca.key_registry()
    assert len(reg) == 2
    for k in reg:
        assert k["key_id"] and k["pubkey_hex"] and k["valid_from"]
        assert k["status"] in ("active", "superseded", "revoked")
    assert sum(k["status"] == "active" for k in reg) == 1


def test_subvention_family_has_a_supersession_chain(engine):
    """MISS is notified financial year by financial year, so it must chain."""
    assert engine.governing_clauses("2024-06-01")["subvention"] == \
        "MISS-2425/subvention-rate"
    assert engine.governing_clauses("2026-09-01")["subvention"] == \
        "MISS-2526/subvention-rate"
    assert engine.governing_clauses("2024-06-01")["rate_breach"] == \
        "MISS-2425/rate-overcharge"
    assert "subvention" not in engine.governing_clauses("2024-03-31")


def test_every_rule_family_has_more_than_one_version(engine):
    """A registry whose families never change cannot be tested on time."""
    for family in FAMILIES:
        versions = list(engine.prolog.query(f"clause_family({family}, C)"))
        assert len(versions) >= 2, (family, len(versions))


def test_rate_breach_cites_the_year_that_governed_it(engine):
    """A rate overcharge in FY 2024-25 cites the FY 2024-25 notification."""
    app = dict(_BASE_APP, rate_charged=9.0, kcc_registered=1, loan_amount=150_000)
    for on_date, expected in (("2024-06-01", "MISS-2425/rate-overcharge"),
                              ("2026-09-01", "MISS-2526/rate-overcharge")):
        res = engine.evaluate(app, bank_decision="approve", decision_date=on_date)
        assert res.subvention_eligible, on_date
        assert expected in [v.clause for v in res.violations], (on_date, res.violations)


# ---------------------------------------------------------------------------
# API access control
#
# A system whose purpose is to make lending decisions accountable cannot itself
# be unaccountable. Keys come from the environment and are never written to a
# file in this repository.
# ---------------------------------------------------------------------------
def test_api_keys_are_read_from_the_environment(monkeypatch):
    from src.api.security import load_api_keys, ENV_VAR, auth_enabled
    monkeypatch.delenv(ENV_VAR, raising=False)
    assert load_api_keys() == {}
    assert not auth_enabled()

    monkeypatch.setenv(ENV_VAR, "priya:s3cret, ramesh:t0ken")
    keys = load_api_keys()
    assert keys == {"s3cret": "priya", "t0ken": "ramesh"}
    assert auth_enabled()


def test_api_key_without_a_caseworker_still_authenticates(monkeypatch):
    from src.api.security import load_api_keys, ENV_VAR
    monkeypatch.setenv(ENV_VAR, "bare-secret")
    assert load_api_keys() == {"bare-secret": "unnamed"}


def test_no_api_key_is_committed_anywhere_in_the_repository():
    """The key lives in the environment. Nothing here may hard-code one.

    Naming the variable is fine and necessary -- documenting how to set it is
    the point. What must never appear is a literal value: an assignment whose
    right-hand side is neither a command substitution nor a placeholder.
    """
    import pathlib
    import re
    root = pathlib.Path(__file__).resolve().parent.parent
    assign = re.compile(r"KISANCERT_API_KEYS\s*=\s*([\"\']?)([^\"\'\n]*)\1")
    offenders = []
    for path in (list(root.glob("src/**/*.py")) + list(root.glob("*.md"))
                 + list(root.glob("docs/*.md"))):
        for value in (m.group(2) for m in assign.finditer(path.read_text(errors="ignore"))):
            literal = value.partition(":")[2] or value
            looks_generated = "$(" in value or "<" in value or not literal.strip()
            if not looks_generated:
                offenders.append(f"{path.name}: {value[:40]}")
    assert not offenders, offenders


def test_the_guard_against_committed_keys_actually_catches_one(tmp_path):
    """A guard nobody has seen fail is not a guard."""
    import re
    assign = re.compile(r"KISANCERT_API_KEYS\s*=\s*([\"\']?)([^\"\'\n]*)\1")
    bad = 'export KISANCERT_API_KEYS="priya:8f3c9a1b4e7d2065"'
    good = 'export KISANCERT_API_KEYS="priya:$(openssl rand -hex 24)"'
    m_bad, m_good = assign.search(bad), assign.search(good)
    assert m_bad and "$(" not in m_bad.group(2)
    assert m_good and "$(" in m_good.group(2)


def test_rate_limiter_allows_a_burst_then_refuses():
    from src.api.security import RateLimiter
    limiter = RateLimiter(per_minute=60, burst=5)
    assert all(limiter.allow("priya") for _ in range(5))
    assert not limiter.allow("priya")
    # a different caseworker has their own bucket
    assert limiter.allow("ramesh")


def test_audit_log_records_who_asked_and_what_it_answered(tmp_path):
    from src.api.security import AuditLog
    log = AuditLog(db_path=str(tmp_path / "api_audit.db"))
    log.record(caseworker="priya", client="127.0.0.1", endpoint="/api/audit",
               app_id="A1", decision_date="2026-09-01",
               final_decision="mandatory_review", controlling_clause="KCC-MC/4",
               gated=True, certificate_seq=7)
    entries = log.recent()
    assert len(entries) == 1
    e = entries[0]
    assert e["caseworker"] == "priya"
    assert e["app_id"] == "A1"
    assert e["controlling_clause"] == "KCC-MC/4"
    assert e["gated"] == 1
    assert e["certificate_seq"] == 7
    assert e["at"]


def test_startup_banner_warns_when_authentication_is_off(monkeypatch):
    from src.api.security import startup_banner, ENV_VAR
    monkeypatch.delenv(ENV_VAR, raising=False)
    assert "authentication OFF" in startup_banner()
    monkeypatch.setenv(ENV_VAR, "priya:s3cret")
    assert "authentication ON" in startup_banner()


# ---------------------------------------------------------------------------
# The corpus is drawn from published tables
# ---------------------------------------------------------------------------
def test_every_real_table_is_present_and_carries_its_provenance():
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent / "data" / "real"
    expected = [
        "nss77_agri_households_by_state.csv", "nss77_size_class_by_state.csv",
        "nss77_income_by_size_class.csv", "nss77_indebtedness_by_size_class.csv",
        "nss77_loan_source_by_size_class.csv", "nss77_loan_source_by_state.csv",
        "nss77_tenancy.csv", "nss77_lease_terms.csv",
        "agcensus_2015_16_size_groups.csv",
    ]
    for name in expected:
        path = root / name
        assert path.exists(), name
        first = path.read_text().splitlines()[0]
        assert first.lstrip('"').startswith("#"), f"{name} has no provenance line"
        assert "Statement" in first or "Table" in first, name


def test_published_headline_figures_survive_extraction():
    """Spot-check the extracted tables against the figures the reports print."""
    ind = rs.indebtedness_by_size_class()
    assert ind["allsizes"]["avg_outstanding_loan_rs"] == 74121
    assert ind["allsizes"]["pct_indebted"] == 50.2

    inst = rs.institutional_share_by_size_class()
    assert abs(inst["allsizes"] - 0.696) < 0.004
    assert abs(inst["<0.01"] - 0.280) < 0.004

    inc = rs.monthly_income_by_size_class()
    assert inc["allsizes"] == 10218

    assert abs(rs.agcensus_small_marginal_share() - 0.8608) < 0.0005
    assert len(rs.state_weights()) == 28
    assert abs(sum(rs.state_weights().values()) - 1.0) < 1e-9


def test_the_exclusion_gradient_the_project_exists_to_address():
    """NSS 77 Statement 5.8, the empirical premise of the whole system.

    The smallest holders -- the landless cultivators KCC Master Circular para 4
    covers by name -- get the least of their credit from institutions and the
    most from moneylenders.
    """
    inst = rs.institutional_share_by_size_class()
    ml = rs.moneylender_share_by_size_class()
    assert inst["<0.01"] < inst["0.01-0.40"] < inst["0.40-1.00"] \
        < inst["1.01-2.00"] < inst["2.01-4.00"] < inst["4.01-10.00"]
    assert ml["<0.01"] > 0.5
    assert ml["4.01-10.00"] < 0.2


def test_farmer_categories_are_derived_from_the_tenancy_tables():
    shares = rs.farmer_category_shares()
    assert set(shares) == {"owner_cultivator", "tenant_farmer", "oral_lessee",
                           "share_cropper", "shg_member", "jlg_member"}
    assert abs(sum(shares.values()) - 1.0) < 1e-9
    # Statement 2.5: 13.9% of rural households leased in land.
    leasing = sum(shares[c] for c in ("tenant_farmer", "oral_lessee", "share_cropper"))
    assert abs(leasing - 0.139) < 0.002
    assert shares["owner_cultivator"] > 0.7


# ---------------------------------------------------------------------------
# Defect 13: clause detail must follow the registry, not a hardcoded list
#
# clause_detail dispatched on whole clause identifiers, so every instrument
# added to the registry fell through to a credit-score predicate. A pre-2019
# collateral demand quoted a Rs 1,60,000 threshold when the ceiling was
# Rs 1,00,000, and a PSL-16 entitlement was described on the certificate as
# "credit_score < 600 (lender credit policy)". A certificate must never state a
# test that was not the test applied.
# ---------------------------------------------------------------------------
def _all_clause_ids(engine):
    return sorted(str(r["C"]) for r in engine.prolog.query("clause_instrument(C, _)"))


def test_collateral_ceilings_match_the_rule_base(engine):
    """The table in pipeline.py and the registry in kcc_psl.pl cannot drift."""
    from src.pipeline import COLLATERAL_CEILING_BY_TAG
    for tag, ceiling in COLLATERAL_CEILING_BY_TAG.items():
        # pick a date inside this instrument's own validity window
        rows = list(engine.prolog.query(
            f"instrument('{tag}', _, _, From, _, _, _)"))
        assert rows, tag
        on_date = str(rows[0]["From"])
        got = list(engine.prolog.query(
            f"collateral_free_ceiling('{on_date}', C)"))
        assert got, (tag, on_date)
        assert int(got[0]["C"]) == ceiling, (tag, on_date, got[0]["C"], ceiling)


def test_no_clause_is_described_as_a_credit_score_test_unless_it_is_one(engine):
    from src.pipeline import clause_detail
    app = dict(_BASE_APP)
    for clause in _all_clause_ids(engine):
        predicate = clause_detail(app, clause)["predicate"]
        if clause != "RETAIL/creditworthiness":
            assert "credit_score" not in predicate, (clause, predicate)


def test_every_clause_has_detail_or_says_it_has_none(engine):
    """Falling through silently is the bug. Saying so is the fix."""
    from src.pipeline import clause_detail
    app = dict(_BASE_APP)
    for clause in _all_clause_ids(engine):
        d = clause_detail(app, clause)
        assert set(d) == {"predicate", "observed", "threshold", "margin"}
        assert d["predicate"]
        if d["predicate"].startswith("no predicate-level detail"):
            assert d["observed"] is None and d["threshold"] is None
            assert clause in d["predicate"]


def test_collateral_detail_quotes_the_ceiling_that_governed_that_decision(engine):
    from src.pipeline import clause_detail
    app = dict(_BASE_APP, loan_amount=90_000)
    for clause, expected in (("COLL-10/collateral-demand", 100_000),
                             ("COLL-19/collateral-demand", 160_000),
                             ("COLL-24/collateral-demand", 200_000)):
        d = clause_detail(app, clause)
        assert d["threshold"] == expected, (clause, d)
        assert str(expected) in d["predicate"]
        assert d["margin"] == expected - 90_000


def test_every_version_of_a_rule_shares_its_family_detail(engine):
    """A new version of a rule inherits detail; it does not fall through."""
    from src.pipeline import clause_detail
    app = dict(_BASE_APP)
    families = {}
    for row in engine.prolog.query("clause_family(F, C)"):
        families.setdefault(str(row["F"]), []).append(str(row["C"]))
    for family, clauses in families.items():
        predicates = {clause_detail(app, c)["predicate"] for c in clauses}
        if family in ("collateral_free", "collateral_breach"):
            continue          # these legitimately differ: the ceiling changed
        assert len(predicates) == 1, (family, predicates)


def test_every_clause_reaches_a_redressal_channel(engine):
    """A farmer told a provision was breached must be told where to go."""
    from src.gate.gating import apply_gate, _REDRESSAL
    for clause in _all_clause_ids(engine):
        assert clause in _REDRESSAL, f"{clause} has no explicit redressal channel"
        out = apply_gate("deny", "mandatory_review", True, clause)
        assert out.redressal_channel


def test_a_pre_2019_collateral_breach_is_reported_with_the_right_margin(engine):
    """End to end: the certificate quotes the ceiling in force on the date."""
    from src.pipeline import KisanCert
    kc = KisanCert()
    app = {k: v for k, v in _BASE_APP.items() if k != "dti"}
    app = dict(app, loan_amount=90_000, collateral_demanded=1)
    r = kc.audit(app, app_id="PRE2019", bank_decision="approve",
                 decision_date="2012-06-01")
    breach = [v for v in r.violations if v["clause"].endswith("/collateral-demand")]
    assert breach, r.violations
    assert breach[0]["clause"] == "COLL-10/collateral-demand"
    assert "RPCD.PLFS.BC.No.85/05.04.02/2009-10" in breach[0]["citation"]


# ---------------------------------------------------------------------------
# Defect 14: an isolated authority must not touch the shared key directory
#
# _new_key wrote the unsuffixed pair to the module-level KEY_DIR constant rather
# than to the instance's own key_dir. Constructing a CertificateAuthority
# against a temporary directory and rotating its key therefore overwrote the
# project's signing key -- and the certificates already in the project ledger
# became unverifiable, because the key that signed them no longer existed.
# ---------------------------------------------------------------------------
def test_an_isolated_authority_never_writes_to_the_shared_key_directory(tmp_path):
    import pathlib
    from src.cert.certificate import CertificateAuthority, KEY_DIR

    shared = pathlib.Path(KEY_DIR)
    before = {p.name: p.read_bytes() for p in shared.glob("*")} if shared.exists() else {}

    ca = CertificateAuthority(db_path=str(tmp_path / "l.db"),
                              key_dir=str(tmp_path / "keys"))
    ca.rotate_key("test rotation")
    ca.revoke_key(ca.key_id, "test revocation")

    after = {p.name: p.read_bytes() for p in shared.glob("*")} if shared.exists() else {}
    assert after == before, (
        "an isolated CertificateAuthority modified the shared key directory: "
        f"{sorted(set(before) ^ set(after)) or 'contents changed'}")
    # and it did write into its own directory
    assert list((tmp_path / "keys").glob("*.pem"))


def test_two_authorities_in_different_directories_do_not_share_keys(tmp_path):
    from src.cert.certificate import CertificateAuthority
    a = CertificateAuthority(db_path=str(tmp_path / "a.db"), key_dir=str(tmp_path / "ka"))
    b = CertificateAuthority(db_path=str(tmp_path / "b.db"), key_dir=str(tmp_path / "kb"))
    assert a.public_key_hex() != b.public_key_hex()


# ---------------------------------------------------------------------------
# An altered record and an unattributable one are different things
# ---------------------------------------------------------------------------
def test_an_altered_record_is_reported_as_altered(isolated_ca, audit):
    from src.cert.verify import verify_certificate
    cert = _issue(isolated_ca, audit, "ALT")
    cert["payload"]["final_decision"] = "approve" if \
        cert["payload"]["final_decision"] != "approve" else "deny"
    res = verify_certificate(cert, cert["issuer_pubkey"])
    assert not res["ok"]
    assert res["integrity"] == "altered"
    assert any("altered" in r for r in res["reasons"])


def test_an_intact_record_checked_with_the_wrong_key_is_not_called_altered(
        isolated_ca, audit, tmp_path):
    """Missing the issuer's key is not evidence that anyone edited the record."""
    from src.cert.certificate import CertificateAuthority
    from src.cert.verify import verify_certificate, content_is_intact
    cert = _issue(isolated_ca, audit, "UNATT")
    stranger = CertificateAuthority(db_path=str(tmp_path / "other.db"),
                                    key_dir=str(tmp_path / "otherkeys"))
    res = verify_certificate(cert, stranger.public_key_hex())
    assert not res["ok"]
    assert res["integrity"] == "unattributable"
    assert content_is_intact(cert)
    assert not any("altered" in r for r in res["reasons"])


def test_a_genuine_record_is_intact(isolated_ca, audit):
    from src.cert.verify import verify_certificate
    cert = _issue(isolated_ca, audit, "OK")
    res = verify_certificate(cert, cert["issuer_pubkey"])
    assert res["ok"] and res["integrity"] == "intact"


def test_a_chain_of_unattributable_records_is_not_reported_as_broken(tmp_path):
    """Records signed by a key that is gone: intact, unattributable, not broken."""
    import shutil
    from src.cert.certificate import CertificateAuthority
    from src.cert.verify import verify_chain

    db = str(tmp_path / "l.db")
    keys = tmp_path / "keys"
    ca = CertificateAuthority(db_path=db, key_dir=str(keys))
    for i in range(3):
        _issue(ca, _AUDIT_STUB, f"G{i}")

    # the issuing key is lost, and the registry entry with it
    shutil.rmtree(keys)
    import sqlite3
    with sqlite3.connect(db) as c:
        c.execute("DELETE FROM issuer_keys")

    report = verify_chain(db, pubkey_hex=None)
    assert report["n_certificates"] == 3
    assert report["n_unverifiable"] == 3
    assert report["problems"] == [], report["problems"]
    assert report["ok"], "intact records must not be reported as a broken chain"
    assert any("intact" in w for w in report["warnings"])


def test_a_chain_with_a_real_edit_is_reported_as_broken(tmp_path):
    import json, sqlite3
    from src.cert.certificate import CertificateAuthority
    from src.cert.verify import verify_chain
    db = str(tmp_path / "l.db")
    ca = CertificateAuthority(db_path=db, key_dir=str(tmp_path / "keys"))
    for i in range(3):
        _issue(ca, _AUDIT_STUB, f"E{i}")

    with sqlite3.connect(db) as c:
        row = c.execute("SELECT payload FROM certificates WHERE seq = 2").fetchone()
        payload = json.loads(row[0])
        payload["final_decision"] = "approve"
        c.execute("UPDATE certificates SET payload = ? WHERE seq = 2",
                  (json.dumps(payload),))

    report = verify_chain(db)
    assert not report["ok"]
    assert any("seq 2" in p for p in report["problems"])


# ---------------------------------------------------------------------------
# Defect 16: a malformed decision date silently selected the wrong law
#
# Every temporal comparison in the rule base is a lexical comparison between
# date strings, which is correct for ISO 8601 and silently wrong otherwise.
# "01/09/2026" -- the ordinary Indian format -- sorts before every registered
# instrument, so nothing was in force, no protection attached, and a tenant
# farmer refused on the absence of land title was left refused. "garbage" sorts
# after every instrument and was judged under the 2027 Directions. Neither
# errored; both produced a confident wrong answer on a certificate that
# recorded the malformed string as the law applied.
# ---------------------------------------------------------------------------
_BAD_DATES = ["garbage", "01/09/2026", "09-01-2026", "9999-99-99", "2026-02-30",
              "2026-13-01", "20260901", "2026/09/01", "'); pwned(x", "0",
              # Python 3.11+ date.fromisoformat() reads these as 2026-09-01. They are
              # valid ISO 8601 but are not the YYYY-MM-DD the rule base compares lexically.
              "2026-W36-2", "2026W362", "2026-9-1", "2026-09-01T00:00:00",
              "\uff12\uff10\uff12\uff16-\uff10\uff19-\uff10\uff11"]


@pytest.mark.parametrize("bad", _BAD_DATES)
def test_a_malformed_decision_date_is_refused_not_interpreted(engine, bad):
    from src.rules.engine import InvalidDecisionDate
    with pytest.raises(InvalidDecisionDate):
        engine.evaluate(dict(_BASE_APP), bank_decision="approve", decision_date=bad)


@pytest.mark.parametrize("bad", _BAD_DATES)
def test_registry_lookups_refuse_a_malformed_date_too(engine, bad):
    """/api/instruments takes on_date straight from a query parameter."""
    from src.rules.engine import InvalidDecisionDate
    with pytest.raises(InvalidDecisionDate):
        engine.governing_clauses(bad)
    with pytest.raises(InvalidDecisionDate):
        engine.instruments_in_force(bad)


def test_a_padded_iso_date_is_accepted_and_normalised(engine):
    """Surrounding whitespace is tolerated, but only the canonical text reaches the rules."""
    r = engine.evaluate(dict(_BASE_APP), bank_decision="approve", decision_date=" 2026-09-01 ")
    assert r.law_as_at == "2026-09-01"


def test_the_indian_date_format_no_longer_strands_a_protected_farmer(engine):
    """The specific harm: DD/MM/YYYY used to leave the refusal standing."""
    from src.rules.engine import InvalidDecisionDate
    app = dict(_BASE_APP, farmer_category="tenant_farmer", landholding_acres=0.0,
               state="Karnataka")
    iso = engine.evaluate(app, bank_decision="deny", deny_driver="landholding",
                          decision_date="2026-09-01")
    assert iso.unlawful_denial and iso.controlling_clause == "KCC-MC/4"
    with pytest.raises(InvalidDecisionDate):
        engine.evaluate(app, bank_decision="deny", deny_driver="landholding",
                        decision_date="01/09/2026")


@pytest.mark.parametrize("good", ["2026-09-01", " 2026-09-01 ", "2019-02-07",
                                  "2027-01-01", "2010-06-18"])
def test_valid_iso_dates_are_accepted_and_normalised(engine, good):
    res = engine.evaluate(dict(_BASE_APP), bank_decision="approve",
                          decision_date=good)
    assert res.law_as_at == good.strip()


def test_an_absent_decision_date_defaults_to_today(engine):
    import datetime
    res = engine.evaluate(dict(_BASE_APP), bank_decision="approve",
                          decision_date=None)
    assert res.law_as_at == datetime.date.today().isoformat()


# ---------------------------------------------------------------------------
# Defect 15: Prolog terms are built as text, so every value must be an atom
#
# Facts and queries were both assembled by f-string interpolation with only
# f"'{v}'" quoting. A state recorded as "Jammu's" left an unterminated quoted
# atom that the reader could not recover from; a decision date carrying a
# closing bracket turned active_clause/3 into a conjunction. No attempt ever
# forged an outcome or left a fact behind -- the reader rejected them all --
# but a legal-record system must not be breakable by an apostrophe in a place
# name, and a value must never become part of a goal.
# ---------------------------------------------------------------------------
_INJECTIONS = [
    "Jammu's",                                        # an ordinary apostrophe
    "Punjab'), prior_default(app, 1), state(app, 'X",  # conjunction into a fact
    "Punjab'))). :- assertz(pwned(yes)). foo('",       # a directive
    "back\\slash\\",                                   # trailing backslash
    "quote\" and 'apostrophe'",
    "x" * 2000,
]


@pytest.mark.parametrize("payload", _INJECTIONS)
@pytest.mark.parametrize("field", ["state", "crop", "farmer_category",
                                   "occupation", "activity"])
def test_no_string_field_can_break_or_inject_into_the_rule_base(engine, field, payload):
    """A value is data. It must never become part of the goal or the clause."""
    res = engine.evaluate(dict(_BASE_APP, **{field: payload}),
                          bank_decision="approve", decision_date="2026-09-01")
    assert res.controlling_clause          # a derivation completed
    assert not _holds_safely(engine, "pwned(_)"), f"{field}={payload!r} injected a fact"


@pytest.mark.parametrize("payload", _INJECTIONS)
def test_the_deny_ground_cannot_inject_either(engine, payload):
    res = engine.evaluate(dict(_BASE_APP), bank_decision="deny",
                          deny_driver=payload, decision_date="2026-09-01")
    assert res.controlling_clause
    assert not _holds_safely(engine, "pwned(_)")


def _holds_safely(engine, goal: str) -> bool:
    """True if the goal succeeds; False if the predicate does not exist."""
    try:
        return bool(list(engine.prolog.query(goal)))
    except Exception:
        return False


def test_atom_quoting_escapes_backslash_before_quote(engine):
    """An input ending in a backslash must not escape the closing quote."""
    assert engine._atom("a'b") == r"'a\'b'"
    assert engine._atom("a\\") == r"'a\\'"
    assert engine._atom("a\\'b") == r"'a\\\'b'"


def test_an_injection_does_not_survive_into_the_next_evaluation(engine):
    """The engine is shared and long-lived; nothing may leak between requests."""
    engine.evaluate(dict(_BASE_APP, state="Punjab'), prior_default(app, 1), x('"),
                    bank_decision="approve", decision_date="2026-09-01")
    clean = engine.evaluate(dict(_BASE_APP), bank_decision="approve",
                            decision_date="2026-09-01")
    assert clean.controlling_clause == "PSL-25/9.1(A)(v)"
    assert clean.lawful_decision == "approve"


# ---------------------------------------------------------------------------
# Defect 17: a non-certificate produced a 500 rather than a refusal
#
# "This object cannot be checked" and "this certificate fails verification" are
# different answers, and only the second is about the record. Submitting an
# object with no payload raised a KeyError out of verify_certificate, which the
# API surfaced as a server fault.
# ---------------------------------------------------------------------------
_NOT_CERTIFICATES = [
    {}, {"seq": 1}, None, [], "a string", 42,
    {"seq": 1, "app_id": "a", "issued_at": "x", "prev_hash": "00",
     "hash": "00", "signature": "00"},                       # no payload
    {"seq": 1, "app_id": "a", "issued_at": "x", "payload": "not an object",
     "prev_hash": "00", "hash": "00", "signature": "00"},
    {"seq": 1, "app_id": "a", "issued_at": "x", "payload": {},
     "prev_hash": "00", "hash": "zzz", "signature": "00"},    # hash not hex
]


@pytest.mark.parametrize("obj", _NOT_CERTIFICATES)
def test_a_non_certificate_is_refused_not_crashed_on(obj):
    from src.cert.verify import MalformedCertificate, verify_certificate
    with pytest.raises(MalformedCertificate):
        verify_certificate(obj, "00" * 32)


def test_a_real_certificate_still_passes_the_shape_check(isolated_ca, audit):
    from src.cert.verify import require_certificate_shape, verify_certificate
    cert = _issue(isolated_ca, audit, "SHAPE")
    require_certificate_shape(cert)                      # must not raise
    assert verify_certificate(cert, cert["issuer_pubkey"])["ok"]


def test_the_shape_check_does_not_mask_a_genuine_tamper(isolated_ca, audit):
    """A well-formed but edited certificate must still read as altered."""
    from src.cert.verify import verify_certificate
    cert = _issue(isolated_ca, audit, "SHAPE2")
    cert["payload"]["final_decision"] = "approve"
    res = verify_certificate(cert, cert["issuer_pubkey"])
    assert not res["ok"] and res["integrity"] == "altered"


# ---------------------------------------------------------------------------
# Defects 18 and 19: the encoded rules re-read against the published text
#
# The circulars were downloaded and each encoded constant compared against the
# paragraph it cites. Most matched exactly. Two did not.
# ---------------------------------------------------------------------------
def test_smf_landless_route_respects_the_landholding_limit(engine):
    """Defect 18. PSL-25 para 9.4(iii) as published reads:

        "Landless agricultural labourers, tenant farmers, oral lessees and
         share-croppers WHOSE SHARE OF LANDHOLDING IS WITHIN THE LIMITS
         PRESCRIBED FOR SMFs"

    The qualifier was dropped, so a share cropper operating 20 hectares was
    classified small-and-marginal.
    """
    app = dict(_BASE_APP, farmer_category="share_cropper")
    for acres, expected in [(0.0, True), (4.9, True), (5.2, False),
                            (12.4, False), (49.4, False)]:
        res = engine.evaluate(dict(app, landholding_acres=acres),
                              bank_decision="approve", decision_date="2026-09-01")
        assert res.small_or_marginal is expected, (acres, res.small_or_marginal)


def test_a_landless_tenant_is_still_small_and_marginal(engine):
    """The protected case must be untouched by that correction."""
    res = engine.evaluate(dict(_BASE_APP, farmer_category="tenant_farmer",
                               landholding_acres=0.0, state="Karnataka"),
                          bank_decision="deny", deny_driver="landholding",
                          decision_date="2026-09-01")
    assert res.small_or_marginal and res.unlawful_denial
    assert res.controlling_clause == "KCC-MC/4"


@pytest.mark.parametrize("activity", ["animal_husbandry", "fisheries", "allied"])
def test_the_miss_sub_limit_covers_every_allied_activity(engine, activity):
    """Defect 19. The circular reads:

        "...a maximum sub-limit of Rs 2 lakh per farmer in respect of those
         farmers involved only in activities related to animal husbandry,
         dairy, fisheries, bee keeping ETC."

    The list is open-ended; the encoding named only two of them, so a
    bee-keeper recorded as `allied` got the Rs 3,00,000 crop-loan ceiling.
    """
    under = engine.evaluate(dict(_BASE_APP, activity=activity, loan_amount=190_000),
                            bank_decision="approve", decision_date="2026-09-01")
    over = engine.evaluate(dict(_BASE_APP, activity=activity, loan_amount=250_000),
                           bank_decision="approve", decision_date="2026-09-01")
    assert under.subvention_eligible, f"{activity} at 1.9L should be subvented"
    assert not over.subvention_eligible, f"{activity} at 2.5L is above the 2L sub-limit"


def test_crop_production_keeps_the_three_lakh_ceiling(engine):
    """The sub-limit is for allied activities only; crop loans keep Rs 3 lakh."""
    res = engine.evaluate(dict(_BASE_APP, activity="crop_production",
                               loan_amount=250_000),
                          bank_decision="approve", decision_date="2026-09-01")
    assert res.subvention_eligible
    above = engine.evaluate(dict(_BASE_APP, activity="crop_production",
                                 loan_amount=350_000),
                            bank_decision="approve", decision_date="2026-09-01")
    assert not above.subvention_eligible


def test_the_constants_still_match_the_published_figures(engine):
    """Every figure below was read off the circular it cites."""
    def one(goal, var):
        rows = list(engine.prolog.query(goal))
        return rows[0][var] if rows else None

    # [MISS-2526] RBI/2025-26/193: Rs 3 lakh, 7%, 1.5% subvention, 3% PRI -> 4%
    assert one("miss_ceiling(X)", "X") == 300000
    assert one("miss_allied_ceiling(X)", "X") == 200000
    assert one("miss_concessional_rate(X)", "X") == 7
    assert one("miss_prompt_repayment_incentive(X)", "X") == 3
    # [PSL-25] para 9.4(i),(ii),(v)
    assert one("psl_marginal_ceiling_ha(X)", "X") == 1.0
    assert one("psl_smf_ceiling_ha(X)", "X") == 2.0
    assert one("psl_allied_smf_limit(X)", "X") == 250000
    # [COLL-10 / COLL-19 / COLL-24]
    for date_, ceiling in [("2012-06-01", 100000), ("2021-06-01", 160000),
                           ("2026-09-01", 200000)]:
        assert one(f"collateral_free_ceiling('{date_}', X)", "X") == ceiling
    # 1 acre = 0.40468564224 ha
    ha = one("acres_to_hectares(1.0, X)", "X")
    assert abs(ha - 0.40468564224) < 1e-5


def test_kcc_para_4_encodes_exactly_the_published_categories(engine):
    """KCC Master Circular RBI/2018-19/10, Annex para 4, verbatim:

        i.   Farmers - individual/joint borrowers who are owner cultivators;
        ii.  Tenant farmers, oral lessees & share croppers;
        iii. Self Help Groups (SHGs) or Joint Liability Groups (JLGs) of
             farmers including tenant farmers, share croppers etc.
    """
    got = {str(r["C"]) for r in engine.prolog.query("eligible_category(C)")}
    assert got == {"owner_cultivator",                       # 4(i)
                   "tenant_farmer", "oral_lessee", "share_cropper",   # 4(ii)
                   "shg_member", "jlg_member"}               # 4(iii)
    landless = {str(r["C"]) for r in engine.prolog.query("landless_category(C)")}
    assert landless == {"tenant_farmer", "oral_lessee", "share_cropper"}


# ---------------------------------------------------------------------------
# Real reported cases
#
# Every case in eval/real_cases.py is reconstructed from a documented incident:
# a news report, a State direction, or an RBI enforcement action. They are the
# closest thing to field data available without a lender's records, and two of
# them are harms the system does NOT address.
# ---------------------------------------------------------------------------
def test_the_real_cases_behave_as_recorded():
    from eval.real_cases import run
    caught, gaps, wrong = run()
    assert wrong == 0, f"{wrong} real case(s) behaved unexpectedly"
    assert caught == 6 and gaps == 2, (caught, gaps)


def test_the_known_gaps_are_still_gaps():
    """If a gap ever closes, this fails and the documentation must be updated."""
    from eval.real_cases import REAL_CASES
    from src.pipeline import KisanCert
    kc = KisanCert()
    for c in REAL_CASES:
        if not c.get("known_gap"):
            continue
        res = kc.audit(c["app"], app_id=c["id"], bank_decision=c["decision"],
                       deny_reason_code=c["reason"], decision_date=c["date"])
        assert not res.gated, f"{c['id']} is now caught — update the write-up"
        assert not res.violations, f"{c['id']} now reports a breach"


def test_every_real_case_names_its_source():
    from eval.real_cases import REAL_CASES
    for c in REAL_CASES:
        assert len(c["source"]) > 40, c["id"]
        assert c["facts"] and c["expect"]


def test_the_union_bank_pattern_is_caught_and_dated_correctly(engine):
    """RBI fined Union Bank partly for taking collateral on small agri loans.

    The same Rs 1,80,000 demand is lawful in June 2024 and a breach from
    01-01-2025 — which is the temporal claim, on a real enforcement pattern.
    """
    app = dict(_BASE_APP, loan_amount=180_000, collateral_demanded=1,
               state="Punjab")
    before = engine.evaluate(app, bank_decision="approve", decision_date="2024-06-01")
    after = engine.evaluate(app, bank_decision="approve", decision_date="2026-09-01")
    assert not [v for v in before.violations if "collateral" in v.clause]
    assert [v.clause for v in after.violations if "collateral" in v.clause] == \
        ["COLL-24/collateral-demand"]


# ---------------------------------------------------------------------------
# The auditor's own blind spot, and the one check it can make about it
#
# The system tests the ground the lender RECORDS. It cannot see the ground the
# lender ACTED ON. A lender that wants to refuse a tenant farmer unlawfully can
# simply write a different reason code, and the gate will uphold the refusal.
# That is inherent to the design, not a defect, and these tests pin it so that
# nobody mistakes the system for something stronger than it is.
#
# What the auditor CAN do is check whether the recorded ground is borne out by
# the applicant's own file. It now does, and reports the answer.
# ---------------------------------------------------------------------------
_ENTITLED_TENANT = {
    "occupation": "farmer", "farmer_category": "tenant_farmer",
    "kcc_registered": 1, "activity": "crop_production", "crop": "paddy",
    "landholding_acres": 0.0, "state": "Karnataka", "annual_income": 400_000,
    "existing_emi": 0, "loan_amount": 120_000, "credit_score": 780,
    "prior_default": 0, "collateral_demanded": 0, "rate_charged": 7.0,
    "repaid_on_time": 1,
}


@pytest.mark.parametrize("code,gated", [
    ("no_land_title", True),          # the true ground — caught
    ("low_credit_score", True),       # also disallowed in Karnataka — caught
    ("insufficient_income", False),   # a permitted ground — refusal stands
    ("existing_obligations", False),
    ("loan_amount_above_policy_limit", False),
])
def test_the_recorded_ground_decides_the_outcome(code, gated):
    """Documents the limit: substituting a permitted code defeats the gate."""
    from src.pipeline import KisanCert
    res = KisanCert().audit(dict(_ENTITLED_TENANT), app_id="SUB",
                            bank_decision="deny", deny_reason_code=code,
                            decision_date="2026-09-01")
    assert res.gated is gated, (code, res.gated, res.controlling_clause)


@pytest.mark.parametrize("code,note_fragment", [
    ("prior_default", "prior_default = 0"),
    ("insufficient_income", "debt-to-income"),
    ("existing_obligations", "debt-to-income"),
    ("low_credit_score", "600 cutoff"),
])
def test_a_ground_the_file_refutes_is_reported(code, note_fragment):
    from src.pipeline import KisanCert
    res = KisanCert().audit(dict(_ENTITLED_TENANT), app_id="UNSUP",
                            bank_decision="deny", deny_reason_code=code,
                            decision_date="2026-09-01")
    assert res.ground_supported is False, code
    assert note_fragment in res.ground_support_note, res.ground_support_note


def test_a_genuine_prudential_ground_is_reported_as_borne_out():
    from src.pipeline import KisanCert
    res = KisanCert().audit(dict(_ENTITLED_TENANT, prior_default=1),
                            app_id="SUP", bank_decision="deny",
                            deny_reason_code="prior_default",
                            decision_date="2026-09-01")
    assert res.ground_supported is True
    assert res.controlling_clause == "PRUDENTIAL/repayment-capacity"


def test_an_untestable_ground_says_so_rather_than_guessing():
    """Most grounds are about what the lender required, not a value on the form."""
    from src.pipeline import KisanCert
    res = KisanCert().audit(dict(_ENTITLED_TENANT), app_id="NA",
                            bank_decision="deny", deny_reason_code="no_land_title",
                            decision_date="2026-09-01")
    assert res.ground_supported is None
    assert "not one the application data can test" in res.ground_support_note


def test_an_approval_carries_no_ground_support_verdict():
    from src.pipeline import KisanCert
    res = KisanCert().audit(dict(_ENTITLED_TENANT), app_id="APP",
                            bank_decision="approve", decision_date="2026-09-01")
    assert res.ground_supported is None and res.ground_support_note == ""


def test_the_support_verdict_reaches_the_certificate(isolated_ca):
    """A reader of the certificate must be able to see it."""
    from src.pipeline import KisanCert
    from src.cert.certificate import _PAYLOAD_FIELDS
    assert "ground_supported" in _PAYLOAD_FIELDS
    assert "ground_support_note" in _PAYLOAD_FIELDS
    audit = KisanCert().audit(dict(_ENTITLED_TENANT), app_id="CERT",
                              bank_decision="deny",
                              deny_reason_code="prior_default",
                              decision_date="2026-09-01").to_dict()
    cert = isolated_ca.issue(audit)
    assert cert["payload"]["ground_supported"] is False
    assert "prior_default = 0" in cert["payload"]["ground_support_note"]


def test_flagging_an_unsupported_ground_does_not_change_the_gate():
    """It is reported, not adjudicated. The gate is untouched."""
    from src.pipeline import KisanCert
    kc = KisanCert()
    res = kc.audit(dict(_ENTITLED_TENANT), app_id="G", bank_decision="deny",
                   deny_reason_code="insufficient_income",
                   decision_date="2026-09-01")
    assert res.ground_supported is False
    assert res.final_decision == "deny" and not res.gated


# ---------------------------------------------------------------------------
# The farmer-facing certificate
#
# The console is for a caseworker. This is for the person the certificate is
# about. Two rules are load-bearing and are tested here: the citation is never
# translated, and every non-English rendering carries a visible caution that
# the translation has not been checked.
# ---------------------------------------------------------------------------
from src.api import explanations as ex


def _payload(**over):
    base = {
        "final_decision": "mandatory_review", "controlling_clause": "KCC-MC/4",
        "citation": "Master Circular - Kisan Credit Card (KCC) Scheme, RBI/2018-19/10",
        "law_as_at": "2026-09-01", "decision_date": "2026-09-01",
        "ground": "landholding", "recorded_reason_code": "no_land_title",
        "ground_supported": None, "redressal_channel": "Banking Ombudsman",
        "violations": [],
    }
    base.update(over)
    return base


@pytest.mark.parametrize("lang", list(ex.LANGUAGES))
def test_every_language_renders_a_complete_explanation(lang):
    p = ex.explain(_payload(), lang)
    assert p["lang"] == lang
    assert p["headline"] and p["detail"] and p["rule_text"] and p["ground_label"]
    assert all(p["labels"].values()), "a UI label is missing in " + lang


@pytest.mark.parametrize("lang", list(ex.LANGUAGES))
def test_the_citation_is_never_translated(lang):
    """A grievance officer must be able to look the document up."""
    p = ex.explain(_payload(), lang)
    assert p["clause"] == "KCC-MC/4"
    assert "RBI/2018-19/10" in p["citation"]
    assert p["law_as_at"] == "2026-09-01"


@pytest.mark.parametrize("lang", [c for c in ex.LANGUAGES if c != "en"])
def test_non_english_carries_the_unverified_caution(lang):
    assert ex.explain(_payload(), lang)["unverified_notice"]


def test_english_carries_no_caution():
    assert ex.explain(_payload(), "en")["unverified_notice"] == ""


def test_an_unknown_language_falls_back_to_english():
    p = ex.explain(_payload(), "xx")
    assert p["lang"] == "en"


def test_the_bank_s_own_code_is_shown_not_the_internal_ground():
    """The farmer should read what the bank wrote about them."""
    p = ex.explain(_payload(), "en")
    assert p["recorded_reason_code"] == "no_land_title"
    assert "land in your own name" in p["ground_label"]
    assert p["ground_label"] != "landholding"


def test_the_ground_label_falls_back_to_the_internal_ground():
    p = ex.explain(_payload(recorded_reason_code=""), "en")
    assert "land in your own name" in p["ground_label"]


def test_an_unrecognised_code_is_shown_verbatim_rather_than_dropped():
    p = ex.explain(_payload(recorded_reason_code="noc_not_produced",
                            ground="noc"), "en")
    assert p["ground_label"] == "noc_not_produced"


@pytest.mark.parametrize("decision,tone", [
    ("mandatory_review", "good"), ("deny", "bad"), ("approve", "good")])
def test_each_outcome_has_its_own_headline_and_tone(decision, tone):
    p = ex.explain(_payload(final_decision=decision), "en")
    assert p["tone"] == tone and p["headline"]


def test_a_new_version_of_a_rule_inherits_its_family_wording():
    """The defect-13 lesson, applied to the explanations."""
    for clause in ("KCC-MC/4", "KCC-D26/eligibility"):
        assert "tenant farmers" in ex.explain(
            _payload(controlling_clause=clause), "en")["rule_text"]
    for clause in ("PSL-16/farm-credit", "PSL-20/farm-credit", "PSL-25/9.1(A)(v)"):
        assert "priority-sector" in ex.explain(
            _payload(controlling_clause=clause), "en")["rule_text"]


def test_breaches_are_explained_in_plain_language():
    p = ex.explain(_payload(violations=[
        {"clause": "COLL-24/collateral-demand", "citation": "RBI/2024-2025/96",
         "description": "technical wording"}]), "en")
    assert len(p["breaches"]) == 1
    assert "security" in p["breaches"][0]["text"]
    assert p["breaches"][0]["clause"] == "COLL-24/collateral-demand"


def test_every_translatable_table_covers_every_language():
    """A reviewer working through the translations needs no holes."""
    tables = [ex.UNVERIFIED_NOTICE, *ex.GROUND_LABELS.values(),
              *[v for v in ex.UI.values()],
              ex.CLAUSE_MEANING_BY_SUFFIX["/4"],
              ex.CLAUSE_MEANING_BY_SUFFIX["/no-credit-score-denial"],
              ex.BREACH_MEANING_BY_SUFFIX["/collateral-demand"],
              ex.BREACH_MEANING_BY_SUFFIX["/rate-overcharge"]]
    for t in tables:
        missing = [c for c in ex.LANGUAGES if c not in t]
        assert not missing, f"{missing} missing from {list(t)[:2]}"
    for outcome in ex.OUTCOMES.values():
        for code in ex.LANGUAGES:
            assert code in outcome and len(outcome[code]) == 2


def test_the_certificate_records_the_code_the_lender_wrote():
    from src.pipeline import KisanCert
    from src.cert.certificate import _PAYLOAD_FIELDS
    assert "recorded_reason_code" in _PAYLOAD_FIELDS
    r = KisanCert().audit(dict(_ENTITLED_TENANT), app_id="RC",
                          bank_decision="deny", deny_reason_code="no_land_title",
                          decision_date="2026-09-01")
    assert r.recorded_reason_code == "no_land_title"
    assert r.ground == "landholding"          # the internal mapping, kept too


def test_an_approval_records_no_reason_code():
    from src.pipeline import KisanCert
    r = KisanCert().audit(dict(_ENTITLED_TENANT), app_id="AP",
                          bank_decision="approve", decision_date="2026-09-01")
    assert r.recorded_reason_code == ""
