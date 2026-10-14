
H("A.5  The Gate Under Test")
P("The one-directional property is asserted over the whole corpus rather than "
  "argued. The extract below is the test that fails if any approval is ever "
  "worsened.")
CODE([
 "def test_the_gate_never_worsens_an_approval(corpus):",
 "    worsened = [r for r in corpus",
 "                if r.bank_decision == 'approve'",
 "                and r.final_decision != 'approve']",
 "    assert worsened == [], (",
 "        f'{len(worsened)} approvals were converted to a refusal; '",
 "        'the gate must be one-directional')",
])

H("A.6  Verification Without the Lender")
P("Verification takes a certificate and a public key. The function below is "
  "the whole of what a third party needs; it imports nothing from the "
  "derivation layer.")
CODE([
 "def verify_certificate(cert, pubkey_hex=None, registry=None):",
 "    \"\"\"Returns intact, altered or unattributable.",
 "",
 "    The key is taken from the registry or from one the reader pins.",
 "    It is never taken from the certificate itself: a record signed",
 "    with an outsider's key must not be able to vouch for itself.\"\"\"",
 "    if not content_is_intact(cert):",
 "        return Result('altered', 'hash mismatch')",
 "    key = resolve_key(cert['payload']['key_id'], pubkey_hex, registry)",
 "    if key is None:",
 "        return Result('unattributable', 'signing key not held')",
 "    return (Result('intact', 'signature valid')",
 "            if signature_valid(cert, key)",
 "            else Result('altered', 'signature does not verify'))",
])

H("A.7  Rebuilding the Published Tables")
P("The nine data tables are not committed as opaque numbers. They are "
  "regenerated from the published PDFs, and the extraction asserts against "
  "figures printed in the reports themselves, so that a silent parsing error "
  "cannot pass.")
CODE([
 "# Assertions that fail the extraction if the parse drifts.",
 "assert abs(all_sizes['avg_outstanding_loan_rs'] - 74121) < 1",
 "assert abs(all_sizes['indebted_pct'] - 50.2) < 0.1",
 "assert abs(all_sizes['institutional_pct'] - 69.6) < 0.1",
 "assert abs(smf_share - 86.07) < 0.02      # Agriculture Census 2015-16",
 "assert total_holdings == 146_454_000      # independent of the survey",
])
