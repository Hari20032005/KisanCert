"""Sentences a reviewer could disprove in minutes must not come back.

The final-review report (reports/KisanCert final review improvements.md, section A)
lists claims in the README, speeches and glossary that the code or the literature does
not support. This pins the replacements: stale phrasings are banned, and the
qualifications that replaced them are required. It reads text only.
"""
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = ["README.md", "docs/REVIEW2_SPEECH.md", "docs/DEMO_SPEECH.md",
        "docs/REVIEW2_GLOSSARY.md", "docs/EXPLAINED_FROM_SCRATCH.md", "docs/DEMO_SCRIPT.md"]


def _text(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return re.sub(r"\s+", " ", f.read().replace("\n> ", " ").replace("\n>", " "))


ALL = {rel: _text(rel) for rel in DOCS}

#: (why it fails, pattern). Matched case-insensitively against whitespace-collapsed text.
BANNED = [
    ("A1: temporal law-modelling is 20 years old", r"mostly (it )?ignores the date|and mostly not the date"),
    ("A4: mandatory review adds delay and a human can still refuse", r"never worsens the applicant|can never worsen the applicant|guarantees it can never worsen"),
    ("A6: verification is Python-only; JS and Go canonicalise differently", r"anyone can (verify|check) (it|the certificate|a certificate)?[^.]{0,20}offline|anyone can verify"),
    ("A8: append-only holds only against parties who cannot re-sign", r"append-only ledger"),
    ("A10: a forger without the key also lands in 'unattributable'", r"nothing was altered;? the issuing key|nothing was edited, but the issuing key|so nothing was altered"),
    ("A11: one favourable split, from a 1970s German bank", r"only (AUC|external evidence)[^.]{0,30}external|only AUC that is external|the only AUC i quote as external|external number is 0\.82"),
]


@pytest.mark.parametrize("rel", DOCS)
@pytest.mark.parametrize("why,pattern", BANNED, ids=[b[0].split(":")[0] for b in BANNED])
def test_no_stale_overclaim(rel, why, pattern):
    hit = re.search(pattern, ALL[rel], re.I)
    assert hit is None, f"{rel}: {why}: ...{ALL[rel][max(0, hit.start()-60):hit.end()+60]}..."


@pytest.mark.parametrize("rel", DOCS)
def test_non_repudiation_is_only_ever_disclaimed(rel):
    for m in re.finditer(r"non-repudiation", ALL[rel], re.I):
        before = ALL[rel][max(0, m.start() - 40):m.start()].lower()
        assert "no claim" in before or "not claim" in before, f"{rel}: ...{before}non-repudiation"


@pytest.mark.parametrize("rel", DOCS)
def test_certificate_transparency_is_never_a_comparison_without_its_missing_parts(rel):
    text = ALL[rel]
    if re.search(r"certificate transparency", text, re.I):
        assert re.search(r"merkle", text, re.I), f"{rel} compares itself to CT without saying what it lacks"


REQUIRED = [
    ("README.md", "to the best of my search"),
    ("README.md", "never takes its key from the certificate"),
    ("README.md", "tamper-evident against parties who cannot re-sign"),
    ("README.md", "not evidence about Indian farm lending"),
    ("docs/DEMO_SPEECH.md", "design invariant"),
    ("docs/DEMO_SPEECH.md", "to the best of my search"),
    ("docs/REVIEW2_SPEECH.md", "design invariant"),
    ("docs/REVIEW2_GLOSSARY.md", "operating point"),
    ("docs/REVIEW2_GLOSSARY.md", "design invariant"),
    ("docs/EXPLAINED_FROM_SCRATCH.md", "unverified"),
]


@pytest.mark.parametrize("rel,phrase", REQUIRED)
def test_the_qualification_that_replaced_the_claim_is_present(rel, phrase):
    assert phrase.lower() in ALL[rel].lower(), f"{rel} lacks: {phrase}"
