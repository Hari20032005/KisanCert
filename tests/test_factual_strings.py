"""Facts a banker-examiner can check against rbi.org.in or the UCI repository.

Each of these was wrong, outdated or unverifiable in the build reviewed on
14 October 2026. They are strings, not logic, so the tests pin the strings.
"""
import glob
import json
import os

import pytest

from src.gate import gating
from src.rules.engine import EntitlementEngine

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _text_files():
    out = []
    for pattern in ("src/**/*.py", "src/**/*.pl", "src/**/*.html", "README.md",
                    "docs/DEMO_SCRIPT.md", "docs/DEMO_SPEECH.md", "docs/EXPLAINED_FROM_SCRATCH.md",
                    "docs/REVIEW2_GLOSSARY.md", "docs/REVIEW2_SPEECH.md", "docs/RULE_PROVENANCE.md"):
        out += glob.glob(os.path.join(ROOT, pattern), recursive=True)
    return sorted(set(out))


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


# ---- 3a. the PSL-25 Master Direction number
def test_the_psl25_citation_carries_the_directions_own_number():
    cite = EntitlementEngine().citation_for("PSL-25/9.4").citation
    assert "FIDD.CO.PSD.BC.13/04.09.001/2024-25" in cite     # as RBI's own page prints it
    assert "BC.No.12" not in cite and "BC.12" not in cite          # BC.12 of the same date is a different circular
    assert "RBI/FIDD/2024-25/128" in cite   # the circular number was never in question


def test_no_source_or_doc_still_cites_psl25_as_bc_12():
    stale = [os.path.relpath(p, ROOT) for p in _text_files()
             if "PSD.BC.No.12/04.09.001" in _read(p) and not p.endswith("RULE_PROVENANCE.md")]
    assert stale == [], stale


# ---- 3b. the Ombudsman scheme
def test_the_redressal_channel_names_the_2026_scheme():
    assert gating._OMBUDSMAN == ("RBI Ombudsman under the Reserve Bank - Integrated "
                                 "Ombudsman Scheme, 2026 (cms.rbi.org.in)")
    for clause, channel in gating._REDRESSAL.items():
        assert "Integrated Ombudsman Scheme, 2026" in channel, clause
        assert "Banking Ombudsman" not in channel, clause


def test_the_redressal_channel_never_promises_an_outcome():
    for channel in gating._REDRESSAL.values():
        low = channel.lower()
        for promise in ("overturn", "reverse", "guarantee", "will be", "ensure"):
            assert promise not in low, (promise, channel)


def test_no_source_or_doc_still_names_the_2021_banking_ombudsman_scheme():
    stale = [os.path.relpath(p, ROOT) for p in _text_files()
             if "Banking Ombudsman" in _read(p) or "Ombudsman under RB-IOS" in _read(p)]
    assert stale == [], stale


# ---- 3c. the German Credit label
def test_the_benchmark_says_the_published_coding_was_recoded(tmp_path, monkeypatch):
    from src.model import train
    if not os.path.exists(train.GERMAN_CREDIT_PATH):
        pytest.skip("UCI German Credit file not present")
    monkeypatch.setattr(train, "BENCHMARK_PATH", str(tmp_path / "bench.json"))
    train.benchmark_german_credit()
    with open(tmp_path / "bench.json") as f:
        label = json.load(f)["label"]
    assert "1 = good" in label and "2 = bad" in label and "recoded" in label
    assert "as published" not in label


def test_the_loader_really_does_recode_so_that_one_means_default():
    from src.model import train
    if not os.path.exists(train.GERMAN_CREDIT_PATH):
        pytest.skip("UCI German Credit file not present")
    _, y = train.load_german_credit()
    assert len(y) == 1000 and int(y.sum()) == 300     # 300 bad of 1,000 in the published data


def test_the_notebook_and_its_builder_carry_the_same_correction():
    for rel in ("docs/build_walkthrough_notebook.py", "KisanCert_Walkthrough.ipynb"):
        text = _read(os.path.join(ROOT, rel))
        assert "1 = bad credit (default), as published" not in text, rel
        assert "published coding is 1 = good, 2 = bad" in text, rel
