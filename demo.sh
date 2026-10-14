#!/usr/bin/env bash
# KisanCert — review demonstration.
#
#   ./demo.sh setup    build what the repository does not commit (fresh clone)
#   ./demo.sh check    verify everything runs (do this BEFORE the review)
#   ./demo.sh data     the evidence the problem is real          [beat 1]
#   ./demo.sh evidence the six evaluation tracks                 [beat 5]
#   ./demo.sh real     eight real reported cases                 [beat 6]
#   ./demo.sh defect   defect 16, live                           [beat 7]
#   ./demo.sh serve    start the app for the browser beats       [beats 2-4]
set -u
cd "$(dirname "$0")"
b(){ printf '\n\033[1m%s\033[0m\n%s\n' "$1" "$(printf '=%.0s' $(seq 1 ${#1}))"; }

case "${1:-help}" in
setup)
  # The corpus and the trained models are gitignored, so a fresh clone has neither. This
  # builds only what is missing and never retrains what is there, so it is safe to rerun.
  b "Building what the repository does not commit"
  if [ -e data/synth/kcc_applications.csv ]; then echo "  have  data/synth/kcc_applications.csv"
  else echo "  make  data/synth/kcc_applications.csv"; python3 -m src.data.augment -n 5000 >/dev/null || exit 1; fi
  if [ -e models/risk_xgb.json ] && [ -e models/risk_meta.json ]; then echo "  have  models/risk_xgb.json"
  else echo "  make  models/risk_xgb.json"; python3 -m src.model.train >/dev/null || exit 1; fi
  if [ -e models/reason_classifier.joblib ]; then echo "  have  models/reason_classifier.joblib"
  else
    echo "  make  models/reason_classifier.joblib"; python3 -m src.model.train_reason_classifier >/dev/null || exit 1
    # that script also rewrites a tracked summary with this machine's library versions;
    # the committed one is the reference, so put it back
    git checkout -- eval/reason_classifier_summary.json 2>/dev/null || true
  fi
  [ -e data/raw/german.data ] || echo "  note  data/raw/german.data is absent (UCI, CC BY 4.0, not downloaded for you): the German Credit benchmark and notebook section 7 need it: https://archive.ics.uci.edu/dataset/144"
  echo; echo "Ready. Next: ./demo.sh check"
  ;;
check)
  # The summary is not always the last line: SWI-Prolog prints a harmless warning on exit when the API
  # tests have used it from worker threads. Find the summary wherever it is; if there is none (the
  # artifact guard stopped the run, say) show the end of the output instead.
  b "1. Test suite"; out=$(python3 -m pytest 2>&1)
  line=$(printf '%s\n' "$out" | grep -E '[0-9]+ (passed|failed|error)' | tail -1)
  echo "${line:-$(printf '%s\n' "$out" | tail -4)}"
  b "2. Six evaluation tracks"; python3 -m eval.evaluate 2>&1 | grep -cE '100\.0%|22/22' \
                                  | xargs -I{} echo "{} measures at 100%"
  b "3. Real reported cases";   python3 -m eval.real_cases 2>&1 | tail -4
  b "4. Ready";                 echo "Run ./demo.sh serve, then open http://127.0.0.1:8077"
  ;;
data)
  b "Where farmers' credit actually comes from"
  echo "NSS 77th round, 58,035 households surveyed by the Government of India."
  echo
  python3 -m src.data.real_sources
  ;;
evidence) b "Six evaluation tracks"; python3 -m eval.evaluate ;;
real)     python3 -m eval.real_cases ;;
defect)
  b "Defect 16 — the date format that silently produced the wrong law"
  echo "Identical tenant farmer, refused on 'no land title'."
  echo "Only the way the date is written changes."
  echo
  python3 - <<'PY'
from src.pipeline import KisanCert
from src.rules.engine import InvalidDecisionDate
kc = KisanCert()
app = {"occupation":"farmer","farmer_category":"tenant_farmer","kcc_registered":1,
       "activity":"crop_production","crop":"paddy","landholding_acres":0.0,
       "state":"Karnataka","annual_income":180000,"existing_emi":1500,
       "loan_amount":120000,"credit_score":700,"prior_default":0,
       "collateral_demanded":0,"rate_charged":7.0,"repaid_on_time":1}
for d in ["2026-09-01", "01/09/2026", "garbage"]:
    try:
        r = kc.audit(app, bank_decision="deny", deny_reason_code="no_land_title",
                     decision_date=d)
        print(f"  {d:<14} -> {r.final_decision:<17} protected={r.gated}")
    except InvalidDecisionDate:
        print(f"  {d:<14} -> REFUSED: not an ISO date. Was silently accepted before,")
        print(f"  {'':<14}    and left the farmer refused.")
PY
  ;;
serve)
  b "Starting KisanCert"
  echo "  Caseworker console : http://127.0.0.1:8077/"
  echo "  Farmer certificate : http://127.0.0.1:8077/certificate/1  (after one audit)"
  echo "  Ctrl-C to stop."; echo
  exec python3 -m uvicorn src.api.main:app --port 8077
  ;;
*) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//' ;;
esac
