"""Tests for the refusal-reason classifier and its integration in resolve_ground.

These sit in their own file so tests/test_kisancert.py is untouched.

What is and is not being tested
-------------------------------
Most of the training text was written by the author of the classifier, so a test
that a phrase from that text classifies correctly is a regression check, not
evidence of accuracy on real bank text. The evidence, and its limits, are in
eval/reason_classifier_summary.json. The tests here pin *behaviour that must hold
whatever the data*: abstention, the order of precedence, one-directionality, the
byte-identity of existing certificates, and honest labelling.
"""
import hashlib
import json
import os

import pytest

from src.api import explanations as ex
from src.cert.certificate import _PAYLOAD_FIELDS, canonical
from src.data.augment import generate
from src.model import train_reason_classifier as trc
from src.model.reason_classifier import (
    ACTIONABLE, DATASET_PATH, LABELS, MAX_CHARS, MIN_FLOOR, PROVENANCE_TIERS,
    Classification, ReasonClassifier, ReasonClassifierError, dataset_sha256,
    decide, fit, load_dataset, normalise)
from src.pipeline import (GROUND_SOURCE_RANK, KNOWN_GROUNDS, REASON_CODE_MAP,
                          KisanCert, check_ground_support, resolve_ground)
from eval.golden_cases import GOLDEN_CASES, GOLDEN_DATE
from eval.real_cases import REAL_CASES

SUMMARY_PATH = os.path.join("eval", "reason_classifier_summary.json")


@pytest.fixture(scope="module")
def summary():
    with open(SUMMARY_PATH) as f:
        return json.load(f)


@pytest.fixture(scope="module")
def train_rows():
    return [r for r in load_dataset() if r["split_role"] == "train_eval"]


@pytest.fixture(scope="module")
def clf(summary, train_rows):
    """Trained here, not loaded from models/, so the tests do not depend on what
    has or has not been trained in the working copy."""
    return ReasonClassifier(fit(train_rows, summary["model"]["C_selected"]),
                            summary["confidence_floor"]["value"])


@pytest.fixture(scope="module")
def kc(clf):
    return KisanCert(reason_classifier=clf)


@pytest.fixture(scope="module")
def kc_off():
    return KisanCert(reason_classifier=None)


#: A landless tenant farmer, entitled under KCC-MC para 4(ii), nothing prudential
#: against them. Refusing this applicant on a land ground is what V2 catches.
_TENANT = {
    "occupation": "farmer", "farmer_category": "tenant_farmer", "kcc_registered": 1,
    "activity": "crop_production", "crop": "paddy", "landholding_acres": 0.0,
    "state": "Tamil_Nadu", "annual_income": 150_000, "existing_emi": 1_000,
    "loan_amount": 120_000, "credit_score": 700, "prior_default": 0,
    "collateral_demanded": 0, "rate_charged": 7.0, "repaid_on_time": 1}


def _audit(k, app, text, decision="deny", date="2026-09-01"):
    return k.audit(app, app_id="t", bank_decision=decision,
                   deny_reason_code=text, decision_date=date)


def _payload_hash(res) -> str:
    d = res.to_dict()
    return hashlib.sha256(canonical({k: d.get(k) for k in _PAYLOAD_FIELDS})).hexdigest()


# ---------------------------------------------------------------------------
# normalisation
# ---------------------------------------------------------------------------
def test_a_snake_case_code_and_its_words_look_alike():
    assert normalise("no_land_title") == normalise("No land title") == "no land title"


def test_slashes_survive_because_7_12_is_a_land_record():
    assert "7/12" in normalise("7/12 extract not submitted")


def test_input_is_truncated_not_fed_whole_to_the_model():
    assert len(normalise("a" * 5000)) == MAX_CHARS


# ---------------------------------------------------------------------------
# the classifier: what it proposes, and above all what it declines
# ---------------------------------------------------------------------------
def test_the_ground_is_a_plain_str_in_the_known_vocabulary(clf):
    """numpy strings are str subclasses and serialise, but repr() shows
    np.str_('landholding'), and that reached a certificate note once."""
    c = clf.classify("Applicant could not furnish land ownership documents")
    assert type(c.ground) is str and c.ground == "landholding"
    assert set(ACTIONABLE) <= KNOWN_GROUNDS


@pytest.mark.parametrize("text,ground", [
    # the four phrases from the task brief that are not out of vocabulary. They are
    # held out of the final model's training data (split_role = test_only).
    ("Applicant could not furnish land ownership documents", "landholding"),
    ("patta not available", "landholding"),
    ("CIBIL below cut-off", "credit_score"),
])
def test_phrases_from_the_task_brief_are_read_correctly(clf, text, ground):
    """The *reading* -- the top-ranked ground. Whether it also clears the floor is
    a separate question, measured in
    test_how_much_of_the_brief_and_regional_vocabulary_clears_the_floor."""
    probs, _ = clf.score(text)
    assert probs and max(probs, key=probs.get) == ground


_REGIONAL_TRAINING_PHRASES = [
    "Adangal does not show applicant as cultivator",       # Tamil Nadu
    "RTC not in the name of applicant",                     # Karnataka
    "7/12 utara not in applicant's name",                   # Maharashtra
    "Khatauni mein applicant ka naam nahi hai",             # north India
    "Jamabandi nakal not furnished",
    "Applicant's name absent in record of rights",
]


@pytest.mark.parametrize("text", _REGIONAL_TRAINING_PHRASES)
def test_regional_vocabulary_seen_in_training_is_read_as_landholding(clf, text):
    """The *reading* is right for text the model was shown. Whether it also clears
    the floor is a separate question (below): some of the landholding rows the
    model was trained on still do not (16 of 80 when this was written). This is a smoke test of seen
    vocabulary, not evidence about unseen phrasing, which the summary measures
    and which is weaker."""
    assert clf.classify(text).top_label == "landholding"


def test_how_much_of_the_brief_and_regional_vocabulary_clears_the_floor(clf):
    """Records the cost of safety, and it got worse when real text arrived.

    Harvesting institutional text pushed the derived floor from 0.93 to 0.99,
    because nothing lower is clean on every held-out view once the real rows are
    in. At 0.99 every regional-record phrase below is still *read* as
    landholding -- the argmax is right in all six -- but their top probabilities
    sit in a narrow band just under the bar, so the classifier stays silent.

    This test asserts that band rather than a pass/fail list, so it fails if the
    model drifts materially in either direction. It is deliberately not fixed by
    lowering the floor: a floor clean on every view is the rule."""
    assert clf.floor >= 0.99
    probs = {}
    for t in _REGIONAL_TRAINING_PHRASES:
        pr, _ = clf.score(t)
        assert pr and max(pr, key=pr.get) == "landholding", t
        probs[t] = max(pr.values())

    acts = {t for t, p in probs.items() if p >= clf.floor}
    assert acts == {"Adangal does not show applicant as cultivator"}, sorted(acts)
    silent = [p for t, p in probs.items() if t not in acts]
    assert 0.95 <= min(silent) and max(silent) < clf.floor, probs


def test_the_cooperative_noc_case_abstains_rather_than_guessing(clf):
    """The documented gap R8. Procedural barriers are outside the vocabulary: no
    instrument speaks to them, and mapping one onto landholding would invent a
    protection analysis on a ground the law does not cover. The brief's own phrase
    is held out of training."""
    c = clf.classify("NOC not provided from cooperative society")
    assert c.abstained and c.ground is None and c.abstain_reason == "other"


@pytest.mark.parametrize("text", [
    "TN cooperative dept now seeks NOC from nationalised banks for PACS crop loans",
    "noc_not_produced",                                    # the code in eval/real_cases R8
    "NOC awaited from nationalised bank",
    "No-dues certificate pending",
    "Guarantor required",
    "Income too low",
    "Existing loans too many",
    "Funds not available",
    "Encumbrance certificate not enclosed",    # security diligence, not title
])
def test_out_of_vocabulary_and_non_actionable_reasons_abstain(clf, text):
    assert clf.classify(text).ground is None


@pytest.mark.parametrize("text,why", [
    ("", "too_short"), ("  ", "too_short"), ("ok", "too_short"),
    ("पट्टा उपलब्ध नहीं", "no_known_vocabulary"),          # Devanagari: not covered
    ("பட்டா இல்லை", "no_known_vocabulary"),                # Tamil script: not covered
])
def test_text_with_nothing_to_score_abstains_for_the_stated_reason(clf, text, why):
    c = clf.classify(text)
    assert c.ground is None and c.abstain_reason == why


def test_the_classifier_never_acts_below_its_floor(clf):
    """The invariant the whole design rests on, checked over every row and over
    text the model has never seen."""
    texts = [r["text"] for r in load_dataset()] + [
        "patta copy missing", "Chitta not furnished by the farmer",
        "Khatauni copy missing", "Branch is far from the village",
        "Applicant refused to sign", "xyzzy qwerty", "land", "credit", "7/12"]
    for t in texts:
        c = clf.classify(t)
        if c.ground is not None:
            assert c.ground in ACTIONABLE
            assert c.top_label == c.ground
            assert c.confidence >= clf.floor, (t, c)


def test_a_higher_floor_only_ever_removes_decisions(clf):
    strict = ReasonClassifier(clf.pipeline, 0.999)
    for r in load_dataset():
        a, b = clf.classify(r["text"]), strict.classify(r["text"])
        if b.ground is not None:
            assert a.ground == b.ground
    below = strict.classify("Applicant could not furnish land ownership documents")
    assert below.ground is None and below.abstain_reason == "below_floor"


def test_a_floor_under_a_majority_is_refused(clf):
    with pytest.raises(ValueError):
        ReasonClassifier(clf.pipeline, MIN_FLOOR - 0.01)


def test_classification_is_deterministic(clf):
    t = "Adangal does not show applicant as cultivator"
    assert clf.classify(t) == clf.classify(t)


def test_the_decision_rule_acts_only_on_an_actionable_top_class():
    probs = {"landholding": 0.1, "credit_score": 0.05, "other": 0.85}
    assert decide(probs, 0.5).ground is None
    probs = {"landholding": 0.96, "credit_score": 0.02, "other": 0.02}
    assert decide(probs, 0.93).ground == "landholding"
    assert decide(probs, 0.97).abstain_reason == "below_floor"


# ---------------------------------------------------------------------------
# persistence
# ---------------------------------------------------------------------------
def test_a_saved_classifier_gives_the_same_answers(clf, tmp_path):
    path = clf.save(str(tmp_path / "rc.joblib"))
    again = ReasonClassifier.load(path)
    assert again.floor == clf.floor
    for t in ("patta not available", "CIBIL below cut-off", "NOC not produced"):
        assert again.classify(t) == clf.classify(t)


def test_no_artifact_means_no_classifier_not_an_error(tmp_path):
    assert ReasonClassifier.load(str(tmp_path / "absent.joblib")) is None


def test_an_artifact_that_cannot_be_read_is_an_error_not_a_silent_fallback(tmp_path):
    """A protection the operator believes is on must not quietly be off."""
    bad = tmp_path / "bad.joblib"
    bad.write_bytes(b"not a model")
    with pytest.raises(ReasonClassifierError):
        ReasonClassifier.load(str(bad))


# ---------------------------------------------------------------------------
# the data: provenance has to be in the file, not in a reviewer's head
# ---------------------------------------------------------------------------
def test_every_row_has_a_label_a_known_provenance_and_a_group():
    rows = load_dataset()
    assert len({r["id"] for r in rows}) == len(rows)
    assert len({normalise(r["text"]) for r in rows}) == len(rows), "duplicate phrase"
    for r in rows:
        assert r["label"] in LABELS and r["provenance"] in PROVENANCE_TIERS
        assert r["group"] and r["source"] and r["label_basis"]


def test_kcc_registered_is_accepted_as_a_ground_but_no_rule_tests_it(kc):
    """A third known gap, pinned so it cannot be forgotten.

    `kcc_registered` is in KNOWN_GROUNDS, so a lender recording it is taken at
    face value and never sent to the classifier. But no REASON_CODE_MAP entry
    reaches it and no violation rule tests it: `kcc_registered/2` occurs once in
    the rule base, as a precondition of MISS subvention, which the rule base
    itself notes is not a precondition of priority sector entitlement.

    So a PSL-entitled farmer refused purely for not holding a KCC is left
    refused. Under PSL-25 that looks unlawful. No rule is written for it here
    because no instrument text in hand settles it; this test records the
    behaviour rather than papering over it. If a future change makes the gate
    fire on this case, this test should fail and be rewritten deliberately."""
    assert "kcc_registered" in KNOWN_GROUNDS
    assert "kcc_registered" not in set(REASON_CODE_MAP.values())

    app = dict(occupation="farmer", farmer_category="owner_cultivator",
               activity="crop_production", kcc_registered=0, crop="paddy",
               landholding_acres=1.5, state="Bihar", annual_income=200000,
               existing_emi=1000, loan_amount=120000, credit_score=720,
               prior_default=0, collateral_demanded=0, rate_charged=7.0,
               repaid_on_time=1)
    r = kc.audit(app, bank_decision="deny", deny_reason_code="kcc_registered",
                 decision_date="2026-09-01", app_id="KCCREG-GAP")

    assert r.psl_entitled is True
    # Taken at face value, not classified.
    assert (r.ground, r.ground_source) == ("kcc_registered", "recorded_reason_code")
    # And then nothing tests it. This is the gap.
    assert r.final_decision == "deny"
    assert r.unlawful_denial is False
    assert not r.violations
    assert r.ground_supported is None


def test_an_author_written_topic_group_never_mixes_labels():
    """Author-written groups are topic-shaped (all the `patta` phrasings, all the
    NOC phrasings), so holding one out removes a whole topic and the group must be
    label-pure.

    Fetched groups are document-shaped instead, because the brief requires every
    row from one document or event to share a group so that leave-one-group-out
    cannot train on one phrasing from an SLBC agenda and test on another from the
    same agenda. A real agenda lists land, CIBIL and procedural reasons side by
    side, so those groups do mix labels by construction. That is the stronger
    leakage guarantee, not a weaker one."""
    fetched = {r["group"] for r in load_dataset()
               if r["fetch_status"] == "fetched_and_substring_verified"}
    by = {}
    for r in load_dataset():
        if r["group"] in fetched:
            continue
        by.setdefault(r["group"], set()).add(r["label"])
    assert all(len(v) == 1 for v in by.values()), {g: v for g, v in by.items() if len(v) > 1}


def test_every_fetched_group_is_one_document():
    """One group per source document, and every row in it carries that document's
    url and a locator inside it."""
    by = {}
    for r in load_dataset():
        if r["fetch_status"] == "fetched_and_substring_verified":
            by.setdefault(r["group"], set()).add(r["url"])
    assert by, "no fetched rows"
    for g, urls in by.items():
        assert len(urls) == 1, (g, urls)


def test_external_rows_name_where_they_came_from():
    """Two kinds of external row, and the file must not blur them.

    The older `source_verbatim` / `source_paraphrase` rows were never fetched --
    they are this repo's own quotations and wordings -- and they say so. The
    `source_institutional` / `source_reported` rows were fetched with curl and
    machine-checked to appear verbatim in the saved page, and they carry a url, a
    retrieval date and a locator."""
    rows = load_dataset()
    unfetched = [r for r in rows if r["provenance"] in ("source_verbatim", "source_paraphrase")]
    assert len(unfetched) >= 12
    for r in unfetched:
        assert r["locator"] and r["fetch_status"] != "not_applicable", r["id"]
        assert "not_opened" in r["fetch_status"] or "not_fetched" in r["fetch_status"], r["id"]

    verified = [r for r in rows if r["provenance"] in ("source_institutional", "source_reported")]
    assert len(verified) >= 30
    for r in verified:
        assert r["fetch_status"] == "fetched_and_substring_verified", r["id"]
        assert r["url"].startswith("http") and r["retrieved"] and r["locator"], r["id"]
        assert r["source"] and not r["source"].startswith("assistant"), r["id"]


def test_author_written_rows_are_marked_as_such_and_name_no_outside_source():
    for r in load_dataset():
        if r["provenance"] == "author_written":
            assert r["source"].startswith("assistant") and not r["url"], r["id"]


def test_the_briefs_phrases_are_held_out_of_training_and_marked_unsourced(train_rows):
    brief = [r for r in load_dataset() if r["provenance"] == "user_brief"]
    assert len(brief) == 4 and all(r["split_role"] == "test_only" for r in brief)
    trained = {normalise(r["text"]) for r in train_rows}
    assert not trained & {normalise(r["text"]) for r in brief}


def test_the_committed_summary_matches_the_committed_dataset(summary):
    """A stale summary is a number nobody can reproduce."""
    assert summary["dataset"]["sha256"] == dataset_sha256()
    from collections import Counter
    live = Counter(f"{r['provenance']}/{r['label']}" for r in load_dataset())
    assert summary["dataset"]["by_provenance_and_label"] == dict(live)


def test_the_summary_states_what_it_does_not_support(summary):
    assert summary["claims"]["not_supported"]
    joined = " ".join(summary["claims"]["not_supported"])
    # The dataset now holds institutional text, so the disclaimer is narrower than
    # it was: not "no real text" but "no text a bank wrote to an applicant".
    assert "a bank's own rejection letter" in joined
    assert "safe but nearly silent" in joined
    ext = [r for r in load_dataset() if r["provenance"] in trc.EXTERNAL]
    assert sum(summary["external_support"].values()) == len(ext)


@pytest.mark.skipif(not os.environ.get("KISANCERT_REDERIVE_FLOOR"),
                    reason="re-derives the whole evaluation (~15 s); set "
                           "KISANCERT_REDERIVE_FLOOR=1 to run")
def test_the_committed_floor_can_be_rederived_from_the_committed_data(summary, train_rows):
    C = summary["model"]["C_selected"]
    scores, _ = trc.logo_scores(train_rows, C)
    views = {"leave_one_group_out": (train_rows, scores)}
    for k, sc in enumerate(trc.seen_vocab_scores(train_rows, C)):
        views[f"seen_vocabulary_repeat_{k}"] = (train_rows, sc)
    floor, _curve = trc.choose_floor(views)
    assert floor == summary["confidence_floor"]["value"]


# ---------------------------------------------------------------------------
# training helpers
# ---------------------------------------------------------------------------
def test_choose_floor_is_the_lowest_floor_clean_in_every_view():
    rows = [{"label": "other"}, {"label": "landholding"}]
    harsh = [{"landholding": 0.91, "credit_score": 0.03, "other": 0.06},   # unsafe above... until 0.91
             {"landholding": 0.99, "credit_score": 0.005, "other": 0.005}]
    kind = [{"landholding": 0.20, "credit_score": 0.05, "other": 0.75},
            {"landholding": 0.99, "credit_score": 0.005, "other": 0.005}]
    floor, curve = trc.choose_floor({"leave_one_group_out": (rows, harsh),
                                     "seen_vocabulary_repeat_0": (rows, kind)})
    assert floor == 0.92          # 0.91 would still decide the `other` row
    assert next(c for c in curve if c["floor"] == 0.91)["unsafe_total"] == 1
    assert next(c for c in curve if c["floor"] == 0.92)["unsafe_total"] == 0


def test_a_swap_between_the_two_actionable_classes_counts_as_unsafe():
    assert trc.unsafe("landholding", "credit_score")
    assert trc.unsafe("other", "landholding")
    assert not trc.unsafe("landholding", "landholding")
    assert not trc.unsafe("landholding", None)        # abstaining is never unsafe


def test_wilson_interval_is_sane():
    lo, hi = trc.wilson(18, 20)
    assert 0.69 < lo < 0.71 and 0.96 < hi < 0.98
    assert trc.wilson(0, 0) is None


# ---------------------------------------------------------------------------
# resolve_ground: the order of precedence
# ---------------------------------------------------------------------------
class _Always:
    """A stand-in classifier that says landholding about anything."""
    floor = 0.99

    def classify(self, text):
        return Classification("landholding", 0.99, "landholding", "", {})


def test_ground_sources_are_ranked_recorded_then_classified_then_model():
    r = GROUND_SOURCE_RANK
    assert (r["recorded_reason_code"] > r["classified_from_text"]
            > r["model_attribution"] > r["none"])


def test_a_recorded_code_always_beats_the_classifier():
    assert resolve_ground("low_credit_score", "annual_income", _Always()) == (
        "credit_score", "recorded_reason_code", False)
    assert resolve_ground("no_land_title", None, _Always())[1] == "recorded_reason_code"


def test_a_raw_fact_name_is_still_an_exact_hit():
    assert resolve_ground("credit_score", None, _Always()) == (
        "credit_score", "recorded_reason_code", False)


def test_text_the_map_does_not_know_goes_to_the_classifier_and_is_marked_inferred():
    assert resolve_ground("patta not available", None, _Always()) == (
        "landholding", "classified_from_text", True)


def test_classification_never_falls_through_to_model_attribution(clf):
    """The lender did record a reason. Where the classifier abstains the text
    passes through exactly as before; the model is not consulted."""
    got = resolve_ground("NOC not provided from cooperative society", "credit_score", clf)
    assert got == ("noc not provided from cooperative society",
                   "recorded_reason_code", False)


def test_without_a_classifier_behaviour_is_exactly_what_it_was():
    assert resolve_ground("some_bank_specific_code", None)[2] is False
    assert resolve_ground("patta not available", None) == (
        "patta not available", "recorded_reason_code", False)
    assert resolve_ground(None, "credit_score") == ("credit_score", "model_attribution", True)
    assert resolve_ground(None, None) == (None, "none", False)


def test_the_trace_is_filled_only_when_the_classifier_was_acted_on(clf):
    t = {}
    resolve_ground("no_land_title", None, clf, t)
    assert t == {}
    resolve_ground("NOC not provided from cooperative society", None, clf, t)
    assert t == {}
    # "patta not available" ranks landholding but sits below the 0.99 floor, so
    # it abstains and writes no trace. Use a phrase that actually clears the bar.
    resolve_ground("patta not available", None, clf, t)
    assert t == {}
    resolve_ground("Applicant could not furnish land ownership documents", None, clf, t)
    assert t["classification"].ground == "landholding"


# ---------------------------------------------------------------------------
# end to end
# ---------------------------------------------------------------------------
def test_a_tenant_refused_in_the_banks_own_words_is_now_protected(kc, kc_off):
    text = "Adangal does not show applicant as cultivator"
    before = _audit(kc_off, _TENANT, text)
    after = _audit(kc, _TENANT, text)
    assert not before.gated and before.final_decision == "deny"      # today's silence
    assert after.gated and after.final_decision == "mandatory_review"
    assert after.controlling_clause == "KCC-MC/4"
    assert after.ground == "landholding"
    assert after.ground_source == "classified_from_text" and after.ground_inferred is True
    assert after.recorded_reason_code == text          # the bank's words, unaltered
    assert "classifier" in after.ground_support_note and "floor" in after.ground_support_note


def test_the_cooperative_noc_refusal_is_unchanged_end_to_end(kc, kc_off):
    text = "NOC not provided from cooperative society"
    a, b = _audit(kc, _TENANT, text), _audit(kc_off, _TENANT, text)
    assert a.ground_source == "recorded_reason_code" and a.ground_inferred is False
    assert not a.gated and a.final_decision == "deny"
    assert _payload_hash(a) == _payload_hash(b)      # abstaining changes nothing at all


def test_the_classified_ground_has_no_new_payload_field(kc):
    assert _PAYLOAD_FIELDS.count("ground_source") == 1
    cert_fields = set(_audit(kc, _TENANT, "patta not available").to_dict())
    assert set(_PAYLOAD_FIELDS) <= cert_fields          # nothing was added to the schema


def test_a_credit_score_reading_is_worded_as_read_not_recorded(kc):
    owner = dict(_TENANT, farmer_category="owner_cultivator", landholding_acres=2.0,
                 state="Punjab", credit_score=700)
    r = _audit(kc, owner, "CIBIL score is less than required")
    assert r.ground == "credit_score" and r.ground_supported is False
    assert r.ground_support_note.startswith("read from the reason text as")
    assert "recorded as" not in r.ground_support_note


def test_a_recorded_code_keeps_its_original_wording():
    owner = dict(_TENANT, farmer_category="owner_cultivator", landholding_acres=2.0,
                 state="Punjab", credit_score=700)
    ok, note = check_ground_support(owner, "credit_score", "deny")
    assert ok is False and note.startswith("recorded as")


def test_the_classifier_cannot_create_a_refusal(kc, kc_off):
    """One-directional: an approval stays an approval whatever text is attached."""
    for row in generate(120, seed=7):
        if row.bank_decision != "approve":
            continue
        app = {k: getattr(row, k) for k in _TENANT if hasattr(row, k)}
        a = _audit(kc, app, "patta not available", decision="approve", date=row.decision_date)
        b = _audit(kc_off, app, "patta not available", decision="approve", date=row.decision_date)
        assert a.final_decision == "approve" and not a.gated
        assert _payload_hash(a) == _payload_hash(b)


def test_existing_certificates_are_byte_identical_with_the_classifier_on(kc, kc_off):
    """Golden cases, the eight real cases, and 300 corpus rows with and without a
    recorded code. Every one has a code the exact map knows (or none), so the
    classifier must not change a single payload hash."""
    n = 0
    for c in GOLDEN_CASES:
        a = kc.audit(c["app"], app_id=c["id"], bank_decision=c["bank_decision"],
                     deny_reason_code=c.get("deny_driver"),
                     decision_date=c.get("on_date", GOLDEN_DATE))
        b = kc_off.audit(c["app"], app_id=c["id"], bank_decision=c["bank_decision"],
                         deny_reason_code=c.get("deny_driver"),
                         decision_date=c.get("on_date", GOLDEN_DATE))
        assert _payload_hash(a) == _payload_hash(b), c["id"]
        n += 1
    for c in REAL_CASES:
        a = _audit(kc, c["app"], c["reason"], c["decision"], c["date"])
        b = _audit(kc_off, c["app"], c["reason"], c["decision"], c["date"])
        assert _payload_hash(a) == _payload_hash(b), c["id"]
        n += 1
    keys = ("occupation", "farmer_category", "kcc_registered", "activity", "crop",
            "landholding_acres", "state", "annual_income", "existing_emi", "loan_amount",
            "credit_score", "prior_default", "collateral_demanded", "rate_charged",
            "repaid_on_time")
    for row in generate(300, seed=42):
        app = {k: getattr(row, k) for k in keys}
        for code in (row.deny_reason_code or None, None):
            a = kc.audit(app, app_id="c", bank_decision=row.bank_decision or None,
                         deny_reason_code=code, decision_date=row.decision_date)
            b = kc_off.audit(app, app_id="c", bank_decision=row.bank_decision or None,
                             deny_reason_code=code, decision_date=row.decision_date)
            assert _payload_hash(a) == _payload_hash(b)
            n += 1
    assert n > 600


def test_the_pipeline_can_run_with_the_classifier_switched_off(kc_off):
    assert kc_off.reason_classifier is None
    assert _audit(kc_off, _TENANT, "patta not available").ground_source == "recorded_reason_code"


# ---------------------------------------------------------------------------
# explanations: the new ground_source, in all five languages
# ---------------------------------------------------------------------------
def _classified_payload(**over):
    p = {"final_decision": "mandatory_review", "controlling_clause": "KCC-MC/4",
         "citation": "RBI/2018-19/10", "law_as_at": "2026-09-01",
         "decision_date": "2026-09-01", "ground": "landholding",
         "ground_source": "classified_from_text", "ground_inferred": True,
         "recorded_reason_code": "patta not available", "violations": []}
    p.update(over)
    return p


def test_the_new_ground_source_is_labelled_in_every_language():
    for source, table in ex.GROUND_SOURCE_NOTES.items():
        assert set(table) == set(ex.LANGUAGES), source
    for ground, table in ex.GROUND_READING.items():
        assert set(table) == set(ex.LANGUAGES), ground
    assert "classified_from_text" in ex.GROUND_SOURCE_NOTES


@pytest.mark.parametrize("lang", list(ex.LANGUAGES))
def test_a_classified_ground_shows_the_banks_words_and_flags_the_reading(lang):
    p = ex.explain(_classified_payload(), lang)
    assert p["ground_label"] == "patta not available"      # the bank's words, verbatim
    assert p["ground_source"] == "classified_from_text"
    note = p["ground_source_note"]
    assert note and "{" not in note and "}" not in note, "placeholder left in the note"
    assert ex._pick(ex.GROUND_READING["landholding"], lang) in note
    assert p["ground_label"] != ex._pick(ex.GROUND_LABELS["no_land_title"], lang), \
        "the bank must not be shown saying something it did not say"


@pytest.mark.parametrize("lang", [c for c in ex.LANGUAGES if c != "en"])
def test_the_non_english_notes_carry_the_unverified_caution(lang):
    assert ex.explain(_classified_payload(), lang)["unverified_notice"]


def test_other_ground_sources_are_presented_exactly_as_before():
    p = ex.explain(_classified_payload(ground_source="recorded_reason_code",
                                       recorded_reason_code="no_land_title"), "en")
    assert p["ground_source_note"] == ""
    assert "land in your own name" in p["ground_label"]
    p = ex.explain(_classified_payload(ground_source="model_attribution",
                                       recorded_reason_code=""), "en")
    assert p["ground_source_note"] == ""


def test_the_credit_score_reading_is_labelled_too():
    p = ex.explain(_classified_payload(ground="credit_score",
                                       recorded_reason_code="CIBIL below cut-off"), "en")
    assert "credit score" in p["ground_source_note"]
    assert p["ground_label"] == "CIBIL below cut-off"
