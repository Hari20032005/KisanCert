"""Stop once, with one instruction, when the generated artifacts are missing.

`models/` and the synthetic corpus are gitignored: they are rebuilt from the committed
real tables and the committed scripts, not stored. On a fresh clone the suite used to
fail 19 tests and error on 32 more, with nothing saying why. That reads as 51 defects.
It is one missing step, so say so.

Set KISANCERT_SKIP_ARTIFACT_CHECK=1 to run only tests that need none of these.
"""
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = (
    "data/synth/kcc_applications.csv",       # python3 -m src.data.augment -n 5000
    "models/risk_xgb.json",                  # python3 -m src.model.train
    "models/risk_meta.json",                 # python3 -m src.model.train
    "models/reason_classifier.joblib",       # python3 -m src.model.train_reason_classifier
)


def pytest_sessionstart(session):
    if os.environ.get("KISANCERT_SKIP_ARTIFACT_CHECK") == "1":
        return
    missing = [p for p in REQUIRED if not os.path.exists(os.path.join(ROOT, p))]
    if missing:
        pytest.exit(
            "\nThe generated artifacts are missing, so most of the suite cannot run:\n  "
            + "\n  ".join(missing)
            + "\n\nThey are gitignored and rebuilt, not committed. Run:\n\n    ./demo.sh setup\n"
            "\n(or the three commands under 'Run it' in README.md). To run only tests that need\n"
            "none of them: KISANCERT_SKIP_ARTIFACT_CHECK=1 python3 -m pytest <file>\n",
            returncode=4)
