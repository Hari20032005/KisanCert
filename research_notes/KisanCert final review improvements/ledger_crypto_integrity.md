# Ledger and cryptographic integrity of the KisanCert certificate layer: critique, evidence and cheapest credible fixes

*Scope: hash-chained, Ed25519-signed certificate ledger (`src/cert/certificate.py`, `src/cert/verify.py`). Researched 13 Oct 2026. Primary sources (RFC text, specs, the project's own code) were read directly; where a claim rests only on a search-result summary or a secondary/vendor page, that is stated in the item or in Gaps. Hour estimates are my own judgement, not sourced. Items marked "(executed)" were run by me against the project's real modules in a temp directory (nothing in the project's `data/` or `keys/` was touched).*

## 1. What a plain hash chain does and does not protect against (tail truncation, rollback, equivocation) and what real systems do

### Takeaway
Confirmed: a hash chain, even with every record signed, cannot detect deletion of the last N records, rollback to an older state, or an issuer showing two different (each internally valid) histories, because each prefix of a valid chain is itself a valid chain and the issuer holds the signing key. I reproduced all three against the project's own code (section 8). Real systems close the gap by publishing a signed head and having independent parties (monitors, witnesses, timestamp authorities) remember it.

### Cited Findings
- Ma and Tsudik state that earlier hash-chain schemes (Schneier-Kelsey, Bellare-Yee, Holt) do not defend against the truncation attack, "a special kind of deletion attack whereby the attacker deletes a contiguous subset of tail-end log entries"; Section 2.2 explains that a hash-chain element only protects records generated before it, so truncating later entries is not detected unless the verifier already knows the current chain value — [Ma & Tsudik, "A New Approach to Secure Logging", DBSEC 2008, Sections 1 and 2.2](https://dl.ifip.org/index.html/db/conf/dbsec/dbsec2008/MaT08.pdf)
- The same paper says the Holt public-key variant (signed entries, i.e. the same shape as KisanCert) "is still vulnerable to truncation attacks" — [Ma & Tsudik, Section 2.2](https://dl.ifip.org/index.html/db/conf/dbsec/dbsec2008/MaT08.pdf)
- Crosby and Wallach: "Tamper-evidence requires auditing. If the log is never examined, then tampering cannot be detected." Their model has an untrusted logger that signs a commitment per event; auditors and clients must keep and exchange commitments (Section 2) — [Crosby & Wallach, USENIX Security 2009, Section 2](https://www.usenix.org/legacy/event/sec09/tech/full_papers/crosby.pdf)
- Crosby and Wallach describe the rollback/fork attack explicitly: a dishonest logger "rolling back the log, creating a new fork on which it inserts new events, and abandoning the old fork"; it is caught only if auditors hold earlier commitments and demand an incremental proof (Section 2.1.2) — [Crosby & Wallach, Section 2.1.2](https://www.usenix.org/legacy/event/sec09/tech/full_papers/crosby.pdf)
- Crosby and Wallach: the log stays tamper-evident only "if clients gossip their received commitments from the logger to at least one honest auditor"; their conclusion lists "not logging events, removing unaudited events, or forking the log" as what continuous auditing is for (Sections 3 and 8) — [Crosby & Wallach](https://www.usenix.org/legacy/event/sec09/tech/full_papers/crosby.pdf)
- Crosby and Wallach's related-work section cites Haber-Stornetta timestamping and the commercial service Surety, which "publishes their head commitment in a newspaper once a week", i.e. periodic external publication of the head is the oldest anchoring technique (Section 7) — [Crosby & Wallach, Section 7](https://www.usenix.org/legacy/event/sec09/tech/full_papers/crosby.pdf)
- RFC 6962 (CT v1) Section 5: "All clients should gossip with each other, exchanging STHs at least; this is all that is required to ensure that they all have a consistent view"; Section 7.3: violation of append-only is detected by "global gossiping" of the latest Signed Tree Heads — [RFC 6962](https://www.rfc-editor.org/rfc/rfc6962.html)
- RFC 9162 (CT v2) Section 1: the log auditing mechanisms "can be circumvented by a misbehaving log that shows different, inconsistent views of itself to different clients. Therefore, it is necessary to treat each log as a trusted third party"; mechanisms to avoid that trust are out of scope — [RFC 9162, Section 1](https://www.rfc-editor.org/rfc/rfc9162.html)
- RFC 9162 Section 11.3 ("Misbehaving Logs"): conflicting views at different times/to different parties are a listed misbehaviour; detecting append-only violation needs multiple clients comparing STHs, "known as 'gossip', is an active area of research and not defined here" — [RFC 9162, Section 11.3](https://www.rfc-editor.org/rfc/rfc9162.html)
- RFC 9162 Section 8.3 lists four audit properties: MMD, STH frequency, append-only, and "the consistency of the log view presented to all query sources" — [RFC 9162, Section 8.3](https://www.rfc-editor.org/rfc/rfc9162.html)
- Modern witness approach: the C2SP transparency-log witness protocol has a log request a cosignature on each new checkpoint, supplying a consistency proof; the witness checks consistency against the last checkpoint it saw and returns a timestamped cosignature, so inclusion proofs can be "verified offline" — [C2SP tlog-witness (editor's copy)](https://raw.githubusercontent.com/C2SP/C2SP/main/tlog-witness.md)
- Sigsum (Ed25519-based minimal transparency log) has witnesses poll the log's tree head, verify consistency, and cosign; a verifier's trust policy sets how many witnesses must have cosigned. Source is a search-result summary of the Sigsum docs, not the page itself — [Sigsum getting started](https://www.sigsum.org/getting-started/)
- Rekor v2 (Sigstore) went GA on 10 Oct 2025; it returns inclusion proofs on upload that "should be persisted alongside artifacts and their signatures"; the post says witnessing "will be implemented soon" (no detail on cosignatures or checkpoint format) — [Sigstore blog, Rekor v2 GA](https://blog.sigstore.dev/rekor-v2-ga/)
- Hash chains in git do not give freshness: a Tor Project ticket shows a signed git tag swapped for an older signed tag still verified, and the GNU Guix supply-chain paper describes rollback/"teleport" attacks by an attacker who can modify branch references — [Tor ticket 30479](https://trac.torproject.org/projects/tor/ticket/30479); [Guix paper, arXiv 2206.14606](https://arxiv.org/pdf/2206.14606)
- Research on split-view and gossip in verifiable data structures: preventing equivocation needs everyone to see one global log, via witnessing or gossip (listed in search results, not opened) — [Transparency.dev Summit 2025 talk on split view](https://transparency.dev/summit2025/talks/split-view.html); [Think Global, Act Local, arXiv 2011.04551](https://arxiv.org/pdf/2011.04551)

### Inferences
- In KisanCert the signer, the database owner and the "auditor" are the same party, so a verifier holding only the ledger cannot distinguish "never issued" from "issued then deleted", or "issued A" from "issued A, later replaced by A'". The only independent memory of the chain is whatever third parties hold: each farmer's own copy of a certificate (which proves that record existed, with seq and prev_hash) and any externally published head.
- A certificate in a third party's hands is still useful evidence: if the issuer later publishes a different record for the same `seq`, the two signed records together are signed proof of equivocation (shown in section 8, test 3). The weakness is that nobody is currently collecting those copies.
- Whether this matters depends on the threat model: if the lender runs the KisanCert instance (holds DB and key), the lender is the adversary and none of the existing protections apply to it; if a neutral operator runs it, the risk is insider or compromise only. The examiner will ask which; the answer should be stated in the report.

### Gaps
- I did not read the original Schneier-Kelsey TISSEC 1999 paper; its truncation weakness is taken from Ma and Tsudik's analysis (Section 2.2), a secondary but peer-reviewed source.
- Sigsum and "Think Global, Act Local" points come from search-result summaries; the pages were not opened.
- Whether the public Sigsum logs and witnesses are operational and accepting new namespaces in October 2026 was not verified.

## 2. Certificate Transparency (RFC 6962, RFC 9162): is a hash chain a legitimate simplification, and is "like CT" accurate?

### Takeaway
A hash chain is a legitimate simplification at KisanCert's volume (Crosby and Wallach say chains are feasible at low event volume), but "like Certificate Transparency" is overstated: CT's security rests on a signed Merkle tree head that independent monitors and (aspirationally) gossip/witnesses check, and CT itself concedes that without gossip a log must be trusted. KisanCert currently has none of the externally checkable parts, and the issuer is also the log operator, the arrangement CT was built to avoid.

### Cited Findings
- RFC 9162 obsoletes RFC 6962, is Category "Experimental" (not Standards Track), dated December 2021 — [RFC 9162 header and Status of This Memo](https://www.rfc-editor.org/rfc/rfc9162.html)
- Merkle tree definition and domain separation: leaf hash is HASH(0x00 || entry), interior node HASH(0x01 || left || right) (Section 2.1.1); inclusion proofs are Section 2.1.3, consistency proofs Section 2.1.4; the Signed Tree Head is Section 4.10; Monitor is 8.2; Auditing is 8.3 — [RFC 9162](https://www.rfc-editor.org/rfc/rfc9162.html)
- RFC 9162 Section 1: logs "do not themselves prevent misissuance, but they ensure that interested parties ... can detect" it; certificates are submitted to logs by CAs and others; monitors watch logs. The audited entity (CA) and the log operator are different parties — [RFC 9162, Section 1](https://www.rfc-editor.org/rfc/rfc9162.html)
- Section 8.2: a monitor "MUST at least inspect every new entry in every log it watches" — [RFC 9162, Section 8.2](https://www.rfc-editor.org/rfc/rfc9162.html)
- Crosby and Wallach Section 3: classic hash-chain designs "do not permit events to be skipped"; a membership or incremental proof between two commitments "must include every intermediate event", so "Hash chaining schemes ... are only feasible with low event volumes or in situations where every auditor is already receiving every event." Their abstract quantifies the contrast: about 800 MB for a hash chain versus a 3 KB proof for the same statement on an 80-million-event log — [Crosby & Wallach, abstract and Section 3](https://www.usenix.org/legacy/event/sec09/tech/full_papers/crosby.pdf)
- RFC 6962 Section 5 expects an "exact mechanism for gossip" in a separate document; RFC 9162 Section 11.3 still calls gossip "an active area of research and not defined here" — [RFC 6962](https://www.rfc-editor.org/rfc/rfc6962.html); [RFC 9162](https://www.rfc-editor.org/rfc/rfc9162.html)
- Deployment status (secondary): Let's Encrypt's Sunlight and the Static CT API replace RFC 6962's dynamic read endpoints with static tiles; Chrome began accepting static-ct-api logs in Chrome 134 and in Nov 2025 proposed dropping the requirement for an RFC 6962 log. I found no result confirming deployment of RFC 9162 itself — [Let's Encrypt, Introducing Sunlight](https://letsencrypt.org/2024/03/14/introducing-sunlight); [Chrome CT policy thread](https://groups.google.com/a/chromium.org/g/ct-policy/c/HBFZHG0TCsY)

### Inferences
- What is lost by using a chain instead of a Merkle tree: (i) compact inclusion proofs, so a farmer cannot prove "my record is in the ledger as of head H" without the intervening records' hashes; (ii) consistency proofs, so an auditor must replay the chain from the old head to the new one (O(n) in the delta, trivial at KisanCert's scale); (iii) selective/partial audits. What is not lost: tamper-evidence relative to a head that someone else holds. A chain head plus `seq` is as good a compact commitment as a Merkle root for anchoring purposes.
- Accurate wording for the report: "a hash-chained, signed, append-only ledger in the spirit of git and of the signed-checkpoint idea behind CT; unlike CT it has no Merkle inclusion/consistency proofs, no independent monitors and no witnesses." Saying "like CT" without that sentence invites the attack.
- Better analogy to offer the examiner: KisanCert plays the role of a CT log (it holds the append-only record), lenders play the role of CAs (they supply the decisions), and farmers/ombudsman play monitors. In that mapping RFC 9162 Section 1 says the log must be trusted unless gossip/witnessing is added. That is exactly the gap that section 3 below closes cheaply.
- Merkle domain separation (0x00/0x01) is only needed if the author moves to a tree; a linear chain over SHA-256 of a self-delimiting canonical record does not need it, but prefixing the signed message with a context string (section 5) is the equivalent hygiene.

### Gaps
- No deployment census for RFC 9162 was found; "RFC 9162 is little deployed" is an inference from the sources above, not a measured fact.
- Chrome's Nov 2025 proposal (dropping the RFC 6962 requirement) was seen only via a search summary; its adoption was not confirmed.

## 3. Cheap external anchoring suitable for a student project

### Takeaway
Easiest credible stack: after each issuance (or on a timer) sign a small checkpoint {ledger_id, seq, head_hash, time}, publish it to a public git repo, and get an RFC 3161 timestamp token for it from a free TSA (FreeTSA) with an OpenTimestamps stamp as an independent second anchor. That is roughly 3 to 5 hours and gives a verifiable "this head existed no later than T" that the issuer cannot retract. Sigstore Rekor is the heaviest and least well matched.

### Cited Findings
- RFC 3161 Section 1: a TSA provides "proof-of-existence" for a datum at an instant, i.e. "evidence indicating that a datum existed before a particular time". It also names the use case "to verify that a digital signature was applied to a message before the corresponding certificate was revoked" and "to indicate ... the time of transaction for entries in a log" — [RFC 3161, Section 1](https://www.rfc-editor.org/rfc/rfc3161.html)
- RFC 3161 Sections 2.4.1 and 2.4.2 define the TimeStampReq/TimeStampResp formats; the nonce field MUST be supported by the TSA; accuracy bounds the genTime — [RFC 3161, Section 2.4](https://www.rfc-editor.org/rfc/rfc3161.html)
- FreeTSA offers an RFC 3161 endpoint at `https://freetsa.org/tsr`; recipe: `openssl ts -query -data FILE -no_nonce -sha512 -out FILE.tsq`, then `curl -H "Content-Type: application/timestamp-query" --data-binary '@FILE.tsq' https://freetsa.org/tsr > FILE.tsr`; verify with `openssl ts -verify -in FILE.tsr -queryfile FILE.tsq -CAfile cacert.pem -untrusted tsa.crt`. The page asks users not to abuse it, states "No logs are saved", and states no SLA or terms. Its TSA certificate was renewed (P-384; timestamps from 16 March 2026 valid to February 2040; the 2016-2026 certificate has expired) — [FreeTSA](https://www.freetsa.org/index_en.php)
- OpenTimestamps: `pip3 install opentimestamps-client`; `ots stamp FILE` creates `FILE.ots` via remote calendars; it "takes a few hours" for Bitcoin confirmation; `ots upgrade` makes the proof self-contained; `ots verify` needs a local Bitcoin Core node (a pruned node is fine); only a digest ever reaches the calendars — [OpenTimestamps client README](https://github.com/opentimestamps/opentimestamps-client/blob/master/README.md)
- The `ots` CLI `stamp` subcommand takes files (no digest flag in `args.py`); `verify` additionally accepts `-d DIGEST` for a hex digest — [opentimestamps-client args.py](https://raw.githubusercontent.com/opentimestamps/opentimestamps-client/master/otsclient/args.py)
- Rekor v2: only `hashedrekord` (artifact) and `dsse` (attestation) entry types; single upload endpoint `/api/v2/log/entries`; log instances rotate by year and URLs are to be distributed via TUF; Rekor v1 is in maintenance mode; Ed25519 is not mentioned in the GA post; the log no longer returns signed timestamps with proofs — [Sigstore blog, Rekor v2 GA](https://blog.sigstore.dev/rekor-v2-ga/)
- Sigsum uses Ed25519 for all signatures, `sigsum-submit -p policy -k secret < data`, and witness cosigning with a quorum policy; it has no MMD (summary-level source) — [Sigsum getting started](https://www.sigsum.org/getting-started/)

### Inferences
Comparison (effort is my estimate; "trust" is who you must believe):

| Option | Effort | What it proves | Trust | Verdict |
|---|---|---|---|---|
| Public git repo of signed checkpoints (GitHub Pages or plain repo, cron/Action pushes `checkpoints.jsonl`) | 1.5 to 2 h | Others can copy the head; later divergence becomes provable by anyone who cloned | The host; commit author dates are client-set, so it is not a trusted clock | Do this, but not alone |
| RFC 3161 token from FreeTSA over the checkpoint | 2 to 3 h | Head existed before TSA time T; also bounds issued_at and key-revocation order (RFC 3161 Section 1 use case) | The TSA and its certificate; no SLA | Best single timestamp; add a second TSA if one is cheaply available |
| OpenTimestamps stamp of the checkpoint file | 1 to 2 h to stamp, plus a later `ots upgrade`; verification wants a Bitcoin node | Head existed before a Bitcoin block time; no single TSA to trust | Bitcoin consensus; calendars only aggregate | Best independent second anchor; slow (hours) so it lags |
| Sigstore Rekor v2 | 4 to 8 h plus unknowns | Inclusion in a public log, tile-based, witnessing planned | Sigstore; needs a Sigstore client, keyless OIDC identity or a supported key type (Ed25519 support not confirmed) | Overkill for now |
| Sigsum log with witnesses | 6 to 10 h | Strongest: split-view detection via witness cosignatures | Witness quorum; public log availability not verified | Stretch goal; mention as future work |

Concrete steps for the recommended stack (about 4 h total, order matters):
1. (45 min) Add a `checkpoints` table and `make_checkpoint()` in `certificate.py`: body `{"v":1,"ledger_id":"kisancert-prod","seq":N,"head":"<hash of record N>","time":"<UTC ISO>"}`, signed over canonical bytes with a context prefix (section 5). Emit after every issuance, or at least hourly.
2. (30 min) Write `checkpoints/checkpoints.jsonl` (append only) plus a hash-only index file `index.csv` of `seq,hash,prev_hash` so any farmer can recompute the chain from their record to the head without the payloads. Hashes of already-public certificates reveal nothing about payloads.
3. (60 min) Cron/GitHub Action: `openssl ts -query` over the latest checkpoint file (or over its SHA-256 digest using OpenSSL's `-digest` option; I did not test that option here), `curl` to `https://freetsa.org/tsr`, store `.tsq/.tsr` alongside; run `openssl ts -verify` in CI as a smoke test.
4. (30 min) `ots stamp checkpoints.jsonl` daily; `ots upgrade` a day later; commit the `.ots` file.
5. (60 min) Verifier: given a certificate and the public repo, check (a) the signature, (b) the chain from its `seq` to the latest checkpoint using `index.csv`, (c) the TSA token. Report "anchored at T" or "not anchored".
6. Publish the public-key fingerprint and repo URL in the project report, in the printed certificate (QR) and on a second channel (for example the supervisor's copy of the report), so the trust anchor is not only in the lender's database.

- Why this answers the "hostile examiner": after step 3 the issuer cannot delete or rewrite records before the last anchored head without publishing a contradicting head, and the contradiction is detectable by anyone with the repo clone and the dated token.
- Residual weakness to state honestly: records issued after the last checkpoint, and the interval until the next one, are unprotected; anchoring at each issuance shrinks that window but increases TSA calls (FreeTSA asks users not to abuse it, so batch per minute or per hour).
- Git commit dates are not evidence of time (inference from git's design; the TSA token is the time evidence).

### Gaps
- I did not verify whether Rekor v2 accepts raw Ed25519 `hashedrekord` entries (the GA post is silent), nor the sigstore-python/cosign flow for submitting a project-held key. This is why Rekor is ranked last.
- No sourced uptime history for FreeTSA; it offers no stated SLA.
- I did not confirm whether `ots verify` can work without a local Bitcoin node in current client versions (the README says a node is needed).
- OpenTimestamps and FreeTSA steps were not executed here, only read from their documentation.

## 4. Canonicalisation: RFC 8785 (JCS) versus the project's custom approach

### Takeaway
The custom canonicaliser is not reproducible by a naive JavaScript or Go verifier for Tamil/Hindi (or any non-ASCII) text, for non-ASCII punctuation such as the em dash, for small or large floats, or for integers above 2^53; I demonstrated each with Node 26.8.2 and Go 1.26 (section 8). RFC 8785 fixes all of these, a maintained pure-Python implementation exists, and the swap is a one-function change. A still more robust alternative is to stop depending on re-serialisation at all and sign/ship the exact bytes (JWS/DSSE style).

### Cited Findings
- RFC 8785 strings (Section 3.2.2.2): output is UTF-8 and non-ASCII characters are emitted as-is; only `\` and `"` and control characters are escaped; lone surrogates MUST cause an error. Section 3.2.4: the final result must be UTF-8 — [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html)
- RFC 8785 numbers (Section 3.2.2.3): serialised as ECMAScript (ECMA-262 Section 7.1.12.1) does; NaN and Infinity MUST cause an error; Appendix B notes true integers should lie within ±(2^53 - 1); Section 3.1 requires I-JSON (RFC 7493) input, no duplicate keys, and recommends strings for bigger integers or higher precision — [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html)
- RFC 8785 sorting (Section 3.2.3): property names sorted recursively by UTF-16 code units as unsigned integers, locale independent; UTF-8 or UTF-32 ordering gives a different order for non-ASCII names and agrees only for 7-bit ASCII names — [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html)
- RFC 8785 does not apply Unicode normalisation; strings must be preserved as received — [RFC 8785, Section 3.1](https://www.rfc-editor.org/rfc/rfc8785.html)
- Trail of Bits' `rfc8785` (pure Python, version 0.1.4, released 27 Sep 2024) is on PyPI; the older `jcs` package is at 0.2.1 — [PyPI rfc8785](https://pypi.org/project/rfc8785/); [PyPI jcs](https://pypi.org/project/jcs/)
- DSSE argues against canonicalisation for signatures: it "SHOULD avoid depending on canonicalization for security"; the verifier should verify the bytes exactly as sent and parse afterwards; it also warns that implementations MUST NOT re-parse the envelope after verification to extract the payload. JWS signs `ASCII(BASE64URL(header) || '.' || BASE64URL(payload))` for the same reason — [DSSE background](https://raw.githubusercontent.com/secure-systems-lab/dsse/master/background.md); [DSSE protocol](https://raw.githubusercontent.com/secure-systems-lab/dsse/master/protocol.md); [RFC 7515](https://www.rfc-editor.org/rfc/rfc7515.html)
- RFC 8037 defines the JOSE `EdDSA` algorithm and the `OKP` key type with `Ed25519` curve, so Ed25519 over a JWS signing input is standardised — [RFC 8037](https://www.rfc-editor.org/rfc/rfc8037.html)
- Project code: `canonical()` is `json.dumps(_normalise_numbers(obj), sort_keys=True, separators=(",",":"), default=str).encode()`; `_normalise_numbers` folds integral floats to int; `json.dumps` defaults (`ensure_ascii=True`, `allow_nan=True`) are unchanged; the docstring itself cites RFC 8785 — [src/cert/certificate.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/cert/certificate.py)

### Inferences
Empirical results (executed, Python 3.10.7, Node v26.8.2, Go 1.26.0), "Python bytes" = what the project signs today:

| Input | Python canonical (signed today) | Naive JS `JSON.stringify` after sort / Go `json.Marshal` | JCS (`rfc8785` 0.1.4) |
|---|---|---|---|
| Tamil "விவசாயி" | `"வி..."` escaped | raw UTF-8 characters (both) | raw UTF-8 (matches JS and Go) |
| Hindi "किसान" | `"कि..."` | raw UTF-8 | raw UTF-8 |
| Non-BMP (U+1F600) | `😀` | raw | raw |
| `0.00001` | `1e-05` | `0.00001` | `0.00001` |
| `1e-7` | `1e-07` | `1e-7` | `1e-7` |
| `1e21` (a float) | folded to the integer `1000000000000000000000` | `1e+21` | `1e+21` |
| `1e300` | a 301-digit integer | `1e+300` | `1e+300` |
| integer 2^53+1 | `9007199254740993` | JS parses to `9007199254740992`; Go (float64) same | rejected (IntegerDomainError) |
| integer 2^64 | `18446744073709551616` | `18446744073709552000` | rejected |
| `NaN` | emits invalid JSON `NaN` | parse error in JS | rejected (FloatDomainError) |
| string containing `<`, `>`, `&` | unchanged | Go escapes to `<`, `>`, `&` by default; JS unchanged | unchanged |
| keys `"￿"` and `"\U00010000"` | `￿` first (code-point order) | JS puts U+10000 first (UTF-16 order); Go keeps `￿` first | UTF-16 order (U+10000 first) |
| integer-like keys `"10","2"` | `"10"` before `"2"` | `JSON.parse` + `JSON.stringify` reorders to `"2","10"` unless keys are sorted explicitly | `"10"` before `"2"` |
| `1e16` (float) | folded to integer `10000000000000000` | `10000000000000000` | `10000000000000000` |
| `0.0` / `-0.0` / `100.0` | `0` / `0` / `100` (via fold) | `0` / `0` / `100` | `0` / `0` / `100` |

- Answer to "would a JS or Go verifier reproduce the same bytes?": not for any payload containing non-ASCII text (Tamil, Hindi, or an em dash, which appears in this repo's source strings), not for floats below about 1e-4 or at/above 1e16 outside the integer fold, not for Go output containing `<`, `>`, `&`, and not for integers above 2^53. The existing integral-float fold removes the one divergence that was observed, not the class.
- The em dash matters: several project source files (`src/cert/*.py`, `src/model/train.py`, `src/data/*.py`, `src/api/main.py`) contain U+2014; I did not check whether each occurrence is a comment or a string, nor whether any such string reaches a signed payload field (the local ledger is empty; I could not run the full pipeline because the project's Python environment is not installed here). No non-ASCII characters were found in the `.py` files under `src/rules`.
- Unicode normalisation is a separate risk for Tamil: U+0BCA (ொ) is a single code point in NFC but U+0BC6 U+0BBE in NFD, and the bytes differ (executed). Devanagari U+0958 is a composition-exclusion character that NFC rewrites to U+0915 U+093C. JCS deliberately does not normalise, so the byte stream must be fixed at ingestion (choose NFC once, at the edge) and verifiers must never normalise. A text pipeline (browser form, database, editor) that normalises silently will make an unmodified certificate verify as altered.
- How small is the change to adopt JCS? About one function: replace the body of `canonical()` with `rfc8785.dumps(obj)` and delete `_normalise_numbers` (JCS already serialises `0.0` as `0`, matching ECMAScript). Needed alongside: remove `default=str` (JCS raises TypeError on datetimes/Decimals, which fails closed and is what you want), convert any decimal money/rate fields to scaled integers or strings, reject floats outside the safe range, add a `canon: "jcs-1"` field inside the signed content, and keep the old path as `canon: "legacy-0"` for existing records. Before switching, run a differential test over the existing ledger: if `legacy(canonical)` equals `jcs(canonical)` for every stored record, no migration of old hashes is needed. Estimated 2 to 3 h including cross-language tests.
- Even more robust (3 to 5 h): publish the exact signed bytes. Add `"signed_b64"` (base64url of the canonical bytes) to the certificate; verifier checks hash and signature on those bytes first, then parses; the displayed JSON is derived data. This is the JWS/DSSE pattern and makes a JS/Go/Rust verifier a ten-line program with no canonicaliser at all. The cost is a larger certificate and a more visible "what you see is derived from what was signed" step.
- Key-order fact worth knowing: Python `sort_keys` and Go sort by code point / UTF-8 bytes; JS and JCS sort by UTF-16 code units; they differ only for keys outside the Basic Multilingual Plane. The payload keys here are ASCII constants, so this is low severity, but a JCS library removes the question.

### Gaps
- I did not test a Rust or Java verifier; Java and Go JCS implementations are listed in RFC 8785 Appendix G (per the fetched summary) but were not run.
- Whether any Tamil/Hindi strings actually reach the signed payload could not be confirmed from the code or the (empty) local ledger; the brief states they do. The Tamil/Hindi text in the repo is in `src/api/explanations.py`.
- The Trail of Bits library's maintenance status beyond its Sep 2024 release was not checked.

## 5. Ed25519 (RFC 8032): signing a precomputed digest, determinism, key custody, and what "non-repudiation" means here

### Takeaway
Signing the 32-byte SHA-256 digest with plain Ed25519 is acceptable and is not the discouraged Ed25519ph, but it trades away EdDSA's collision resilience and lacks domain separation; signing the canonical bytes (or a context-prefixed digest) is slightly better and costs nothing. The "deterministic nonce" claim is accurate. The private key is stored as an unencrypted PEM file beside the database, and the signature proves only possession of that key, not who the lender is, not time, and not completeness.

### Cited Findings
- Variants: Ed25519 is PureEdDSA with empty context; Ed25519ph is HashEdDSA with SHA-512 as prehash (RFC 8032 Section 5.1, Table 1) — [RFC 8032](https://www.rfc-editor.org/rfc/rfc8032.html)
- RFC 8032 Section 4: choice between "collision resilience" and "a single-pass interface"; "PureEdDSA requires two passes over the input." Collision resilience means EdDSA stays secure even if hash collisions can be computed (Section 4; Section 1 item 6) — [RFC 8032, Section 4](https://www.rfc-editor.org/rfc/rfc8032.html)
- RFC 8032 Section 8.5: the prehashed variants are "mainly useful for interoperation with legacy APIs", make the scheme "greatly more vulnerable to weaknesses in hash functions used", and "These variants SHOULD NOT be used" — [RFC 8032, Section 8.5](https://www.rfc-editor.org/rfc/rfc8032.html)
- Determinism: nonce r = SHA-512(dom2 || prefix || M) reduced mod L (Section 5.1.6); Section 8.2 states "EdDSA signatures are deterministic", protecting against bad randomness — [RFC 8032, Sections 5.1.6 and 8.2](https://www.rfc-editor.org/rfc/rfc8032.html)
- Verification subtleties: Section 8.4 (verification requires S < L, hence non-malleable), Section 5.1.7 and 8.8 (cofactored versus unmodified verification; implementations may disagree on edge-case signatures) — [RFC 8032, Sections 8.4 and 8.8](https://www.rfc-editor.org/rfc/rfc8032.html)
- RFC 8032 Section 7.1 provides test vectors for Ed25519 — [RFC 8032, Section 7.1](https://www.rfc-editor.org/rfc/rfc8032.html)
- FIPS 186-5 (effective 3 Feb 2023) approves EdDSA alongside ECDSA — [Federal Register notice, 3 Feb 2023](https://www.govinfo.gov/content/pkg/FR-2023-02-03/html/2023-02273.htm)
- Python `cryptography`: `Ed25519PrivateKey.sign(data)` returns a 64-byte signature over `data`; `verify` raises `InvalidSignature`; raw 32-byte key import/export exists. The page does not mention Ed25519ph or determinism — [cryptography Ed25519 docs](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/)
- Managed key options: AWS KMS announced EdDSA (Edwards25519) in November 2025, key spec `ECC_NIST_EDWARDS25519`, with `ED25519_SHA_512` requiring `MessageType: RAW`; Google Cloud KMS offers `EC_SIGN_ED25519` in PureEdDSA mode — [AWS announcement](https://aws.amazon.com/about-aws/whats-new/2025/11/aws-kms-edwards-curve-digital-signature-algorithm/); [Google Cloud KMS algorithms](https://docs.cloud.google.com/kms/docs/algorithms)
- NIST SP 800-57 Part 1 Rev. 5, Table 1 (p. 45): suggested originator-usage period for a private signature key is 1 to 3 years; "longer or shorter cryptoperiods may be warranted" — [NIST SP 800-57 Pt 1 Rev 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-57pt1r5.pdf)
- RFC 5280 Section 4.2.1.3: the X.509 `nonRepudiation` key-usage bit was renamed `contentCommitment` in recent X.509 editions — [RFC 5280, Section 4.2.1.3](https://www.rfc-editor.org/rfc/rfc5280.html)
- RFC 3161 Section 1 ties "non-repudiation services" to the ability "to establish the existence of data before specified times" — [RFC 3161](https://www.rfc-editor.org/rfc/rfc3161.html)
- Project code: `issue()` signs `bytes.fromhex(cert_hash)` (the 32-byte SHA-256 of the canonical content); `_write_key` writes the private key as PKCS8 PEM with `NoEncryption()` and `chmod 0o600`; `_new_key` additionally writes a second copy as `issuer_ed25519.pem`; key id is `uuid4().hex[:12]`; the key registry (`issuer_keys`) is an ordinary table in the same SQLite file that stores the ledger and is edited with `UPDATE` by `rotate_key()` and `revoke_key()` — [src/cert/certificate.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/cert/certificate.py)

### Inferences
- Digest signing: this is Ed25519 over a 32-byte message, so the RFC 8032 "SHOULD NOT" on Ed25519ph does not apply. The security argument becomes "SHA-256 collision resistance plus Ed25519 unforgeability" instead of "Ed25519 alone". With SHA-256 that is fine in practice. Signing the canonical bytes directly (they are small, a few KB) would keep collision resilience and removes one place where a verifier can forget to recompute (the stored `hash` is then only a chain identifier). If the digest is kept, prefix a context string such as `b"KisanCert/record/v1\x00"` so the same key cannot be tricked into a signature that is valid in another role (for example the checkpoint in section 3). Include `ledger_id` and `canon` version in the signed content.
- A KMS can sign the digest design (AWS RAW mode with a 32-byte message), so moving the key later does not force a format change. This is an inference from the AWS and Google documentation, not a tested flow.
- Determinism claim: accurate for Ed25519 (RFC 8032 Sections 5.1.6, 8.2). It means no RNG failure can leak the key, and identical input gives an identical signature. Do not over-claim: it says nothing about fault attacks on hardware signers or about verification disagreements between libraries (Section 8.8). Use the RFC 8032 Section 7.1 vectors and a cross-library check (Python `cryptography`, Node `crypto`/WebCrypto, Go `crypto/ed25519`) as a regression test.
- Key custody, from cheapest: (a) encrypt the PEM with a passphrase supplied from the environment (`BestAvailableEncryption`) and never store the passphrase in a file; (b) delete the duplicate `issuer_ed25519.pem` and run the service as a dedicated OS user; (c) keep a second, offline "root" key that signs a small key manifest (key id, public key, valid_from, valid_until, status), published in the anchoring repo, so that the validity/revocation list is not an editable table in the issuer's own database; (d) move signing to AWS KMS or Google KMS. Rotation cadence of one year is inside NIST's suggested 1 to 3 years for the originator-usage period. Note that rotation does not stop an attacker who copies the key; only custody and timestamping do.
- What the signature proves: that someone holding the private key signed this exact content. It does not prove the lender made the decision (the issuer here is the auditor, not the lender), does not prove when (the `issued_at` field is inside the signed content but is self-asserted), and does not prove the record is the only or the latest one for that `app_id`. The legitimate claims are origin (issuer), integrity of this record, and, once anchored, "existed no later than T". "Non-repudiation" is a contested term (X.509 itself renamed the bit to contentCommitment); the defensible phrasing is "the issuer cannot plausibly deny signing a record that verifies under its published key, provided the key was under its exclusive control", which is exactly the IT Act s.15 style condition (section 6) and needs the key custody above.

### Gaps
- I did not find an authoritative statement of how Python's OpenSSL-backed verifier treats non-canonical S or small-order points relative to Go and Node; I only have RFC 8032's statement that implementations can disagree (Section 8.8).
- Rekor/Sigstore handling of raw Ed25519 was not verified (section 3).
- No sourced guidance specific to a student project's key ceremony; recommendations above are my judgement.

## 6. Legal admissibility in India: IT Act 2000 and Bharatiya Sakshya Adhiniyam 2023

### Takeaway
A self-managed Ed25519 key is, on my reading of the statutory text, not a legally recognised "electronic signature" or "digital signature" under the IT Act, because those are defined through a subscriber holding a certificate (s.2(1)(zg)) and, for s.3A, a technique listed in the Second Schedule (currently documented as Aadhaar/e-KYC based e-authentication, per secondary sources). The record can still be admissible as an electronic record: the Supreme Court held on 22 May 2026 that the BSA s.63(4) certificate regime, which requires a hash value, is constitutionally valid. So the hash chain's real legal value is supporting the s.63 certificate, and the claim should be "supports admissibility and integrity checking", not "legally signed". I am not a lawyer; flagged uncertainties are listed in Gaps.

### Cited Findings
- IT Act s.2(1)(p): "digital signature" means authentication of an electronic record by a subscriber by an electronic method or procedure in accordance with s.3; s.2(1)(q) "Digital Signature Certificate" is one issued under s.35(4); s.2(1)(ta) "electronic signature" means authentication of an electronic record by a subscriber "by means of the electronic technique specified in the Second Schedule and includes digital signature"; s.2(1)(zg) "subscriber" means "a person in whose name the Electronic Signature Certificate is issued" — [IT Act 2000 as amended (third-party hosted PDF of the Act)](https://iprmentlaw.com/wp-content/uploads/2018/02/Information-Technology-Act-2000.pdf)
- IT Act s.3: a subscriber may authenticate an electronic record by affixing a digital signature; authentication is effected "by the use of asymmetric crypto system and hash function"; "hash function" is defined with pre-image and collision-resistance properties; any person can verify with the subscriber's public key; the key pair is unique to the subscriber — [IT Act s.3](https://iprmentlaw.com/wp-content/uploads/2018/02/Information-Technology-Act-2000.pdf)
- IT Act s.3A: a subscriber may authenticate any electronic record by an electronic signature or authentication technique that is (a) considered reliable and (b) specified in the Second Schedule; reliable means linked to the signatory only, under the signatory's control at signing, and any later alteration of the signature or of the information is detectable (s.3A(2)(a) to (d)), plus any prescribed conditions; the Central Government may add or omit techniques by notification (s.3A(4)) — [IT Act s.3A](https://iprmentlaw.com/wp-content/uploads/2018/02/Information-Technology-Act-2000.pdf)
- IT Act s.4 (electronic records satisfy "in writing" requirements); s.5 (a legal requirement of a signature is met by an electronic signature "affixed in such manner as may be prescribed by the Central Government"); s.15 ("secure electronic signature": signature creation data under the "exclusive control of signatory and no other person" and stored and affixed as prescribed; for digital signatures, the creation data is the private key); s.79A (Central Government notifies Examiners of Electronic Evidence) — [IT Act ss.4, 5, 15, 79A](https://iprmentlaw.com/wp-content/uploads/2018/02/Information-Technology-Act-2000.pdf)
- Second Schedule (secondary): Aadhaar e-KYC based e-authentication was added by notification GSR 61(E) of 27 Jan 2015, and a notification dated 5 March 2019 inserted "other" e-KYC services; these are from practitioner/vendor commentary, which I did not verify against the notifications. The copy of the Act I read has an empty Second Schedule — [SignDesk summary](https://signdesk.com/in/ekyc/amendment-ekyc-techniques-allowed); [Adobe India e-signature page (not opened; HTTP 403)](https://helpx.adobe.com/legal/esignatures/regulations/india.html)
- CCA India guidance on algorithms (secondary summary): CCA advisories require SHA-256 based signature algorithms, covering SHA-256 with RSA and ECDSA with SHA-256; DSC issuance moved to RSA 2048 and SHA-256 from January 2012. No CCA source stating acceptance of Ed25519 DSCs was found — [CCA advisory on SHA-2 and FIPS 140-3](https://www.cca.gov.in/sites/files/pdf/news/Compatibility_with_SHA-2_and_FIPS_140-3_Compliant_Cryptographic_Devices.pdf)
- BSA 2023 s.63 replaces Evidence Act s.65B: electronic output is admissible as a document if the s.63(2) conditions are met, with a certificate under s.63(4) in the prescribed Schedule format; the Schedule certificate has Part A (party producing the record) and Part B (expert); a hash value is entered after "I state that the HASH value/s of the electronic/digital record/s is", with the hash function ticked (SHA-1, SHA-256 and MD5 are named in the secondary sources) — [LiveLaw, how to meet s.63 BSA](https://www.livelaw.in/amp/articles/electronic-evidence-admissibility-section-63-bhartiya-saksha-adhiniyam-2023-261511); [KS&K legal note](https://ksandk.com/litigation/section-63-bharatiya-sakshya-adhiniyam-2023/)
- Supreme Court, Pune Bar Association v. Union of India (order of 22 May 2026, bench of CJI Surya Kant, Bagchi and Pancholi JJ.): upheld s.63(4) BSA; hash value described as "synonymous with an electronic fingerprint"; the Madras High Court view that only s.79A-notified examiners may sign Part B was held not binding, the wider question of who may sign Part B left open — [LiveLaw report](https://www.livelaw.in/amp/top-stories/supreme-court-rejects-challenge-to-s634-bsa-mandating-hash-value-disclosure-for-electronic-evidence-535950)
- The pre-existing rule that the s.65B certificate is a mandatory condition for secondary electronic evidence comes from Arjun Panditrao Khotkar (2020) per secondary commentary — [KS&K legal note](https://ksandk.com/litigation/section-63-bharatiya-sakshya-adhiniyam-2023/)

### Inferences
- Reading s.2(1)(ta), s.2(1)(zg), s.3 and s.3A together, "electronic signature" and "digital signature" in the Act presuppose a subscriber with a Certificate, and s.3A additionally requires a Second Schedule technique. An Ed25519 key held by KisanCert with no CCA-licensed CA certificate does not obviously satisfy either route. It does satisfy the s.3A(2) reliability conditions in substance (unique to the signer, detectable alteration), but those conditions are necessary for s.3A, not sufficient without the Schedule. This is my statutory reading, not a court holding; I found no judgment on self-managed non-certified keys.
- Admissibility of the certificate is a different question from its status as a signed document. As an electronic record it is admissible through s.63 BSA with the s.63(4) certificate; the SHA-256 digest the ledger already computes is the thing the Schedule asks to be written down. So a practical pathway is a one-page s.63 certificate template pre-filled by the verifier tool (record SHA-256, device details, signature of the person in charge, and an expert in Part B), with the ledger chain and anchored timestamp as the supporting technical evidence.
- If a stronger legal posture is needed: a Class 3 organisational DSC from a CCA-licensed CA applied to a PDF rendition of the certificate, or an Aadhaar eSign by the authorised signatory. The Ed25519 ledger signature remains the machine-verifiable layer, the DSC the legally recognised outer layer. Cost and turnaround for a DSC were not researched.
- s.15 and s.3A(2)(b) both turn on exclusive control of the private key. That is a custody argument: the unencrypted PEM beside the database (section 5) is the weakest point against any "secure electronic signature" claim.
- Recommended wording in the report: "tamper-evident, cryptographically signed record designed to support admissibility under s.63 BSA; not claimed to be a statutory electronic signature under s.3A IT Act".

### Gaps
- I could not retrieve primary statute text for the BSA 2023 (India Code and e-Gazette downloads timed out or returned the wrong document), so the s.63 conditions, the Schedule layout and the presumption sections are from secondary commentary. Sources disagree on whether the hash line is in Part A or Part B; check the Schedule itself.
- The IT Act copy I read is a third-party host of the Act as amended up to 2009; later amendments (and the current Second Schedule contents) were not checked against India Code or the CCA site. The DPDP Act 2023 and the Digital India Act proposals were not examined.
- I did not read the Supreme Court order itself, only LiveLaw's report (the SCC Online summary fetch timed out); whether it says anything about electronic signatures is unknown (the report does not suggest it does).
- Whether the BSA's presumptions for "secure" electronic records and signatures (the old Evidence Act ss.85A to 85C analogues) can attach to a non-certified Ed25519 signature was not established.
- CCA-published current key-algorithm rules (including any ECC/EdDSA position) were not located; the one 2026 vendor claim of a CCA guidelines revision to 4.1 is unconfirmed.

## 7. Three-state verification (intact / altered / unattributable): standard practice, and its pitfalls

### Takeaway
Separating "the signature is bad" from "I cannot check it because I lack the key" is standard (GnuPG does exactly this), but the project's middle state is defined on the wrong evidence: a matching unkeyed hash says nothing about whether an adversary edited the record, because an adversary can recompute the hash. A forger without the key produces exactly the "hash matches, signature does not verify" state, which the code reports as "Nothing was altered".

### Cited Findings
- GnuPG's machine-readable status lines distinguish `GOODSIG`, `BADSIG` (signature not verified), `EXPSIG`, `EXPKEYSIG`, `REVKEYSIG`, and `ERRSIG` followed by `NO_PUBKEY` (the public key is not available) as separate outcomes; a missing key is reported as an error to check, not as a pass — [GnuPG doc/DETAILS](https://raw.githubusercontent.com/gpg/gnupg/master/doc/DETAILS)
- RFC 8785 Section 5 (Security) prescribes parse and validate input, then verify the signature, aborting on any failure — [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html)
- RFC 3161 Section 1: time-stamping lets verification of "a digital signature was applied ... before the corresponding certificate was revoked", i.e. validity depends on when the signature was made, not only on whether the key is revoked now — [RFC 3161](https://www.rfc-editor.org/rfc/rfc3161.html)
- Project code: `content_is_intact()` says a record whose hash recomputes correctly "has not been altered, whatever can or cannot be proved about who signed it"; `verify_certificate` returns `intact`, `altered` or `unattributable` (hash matches but the key does not verify the signature); `verify_chain` adds "Nothing was altered; the issuing key is simply not available" for such records — [src/cert/verify.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/cert/verify.py)
- Project code: `verify_certificate_against_registry` falls back to `cert["issuer_pubkey"]` (carried on the certificate) when the key id is not in the registry, adds a warning, and still returns `ok` from the signature check; `/api/verify` repeats the fallback with `cert.get("issuer_pubkey")` — [src/cert/verify.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/cert/verify.py); [src/api/main.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/api/main.py)

### Inferences
- Integrity against accident versus integrity against an adversary: an unkeyed hash detects corruption; only a keyed primitive (signature or MAC) or an externally held copy of the hash detects deliberate edits. Hence "hash matches" cannot support "not altered" in the adversarial sense, and the "unattributable" text is unsound. The accurate third state is "unverified: cannot establish integrity or origin with the keys available", presented as a failure to verify, with sub-causes (no key, wrong key, signature bytes damaged, or forged).
- Suggested vocabulary (maps to GnuPG): VERIFIED (valid signature, key pinned/trusted, key status acceptable at issue time), VERIFIED-WITH-WARNING (valid signature but key superseded or revoked, with the date comparison), BAD (hash mismatch or signature invalid under a trusted key), UNVERIFIED (no trusted key available; includes keys that appear only on the certificate itself), MALFORMED.
- The false-alarm concern behind the original design (not accusing an untouched record of tampering) is legitimate and is better met by canonicalisation (section 4) than by softening the verdict.

### Gaps
- I did not find a named academic taxonomy of "integrity vs authenticity vs attribution" beyond the standard cryptographic definitions; the argument above is standard reasoning, not a cited result.

## 8. Executed checks against the project's own code (evidence for the sections above)

### Takeaway
Run on 13 Oct 2026 in a temp directory with the project's real `CertificateAuthority`, `verify_chain` and `verify_certificate_against_registry`: tail truncation, issuer re-issue (equivocation) and an outsider forgery with an embedded key all returned `ok: True`; a backdated record from a revoked key was reported identically to a genuine pre-revocation record.

### Cited Findings
- Honest ledger of 5 certificates: `verify_chain` ok=True, 5 certificates. After `DELETE FROM certificates WHERE seq > 3`: ok=True, 3 certificates, no problems; a farmer's own copy of certificate 5 still verifies as `intact` — [src/cert/certificate.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/cert/certificate.py); [src/cert/verify.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/cert/verify.py)
- Issuer re-issues seq 4 with a flipped decision (re-chained and re-signed by the issuer's key): `verify_chain` ok=True, 4 certificates; the original certificate 4 held by a farmer also verifies as `intact`, so two valid, conflicting certificates with `seq` 4 exist — same files
- Outsider forgery: a certificate crafted by an attacker, signed with the attacker's own fresh key and carrying that public key in `issuer_pubkey`, returns `{ok: True, integrity: "intact", key_status: "unknown"}` with only a warning that the key is not in the registry — same files
- Revoked-key backdating: after `revoke_key()`, a record claiming `issued_at` 2019-01-01 (before the key existed), signed with the leaked key, returns `ok=True, integrity=intact, key_status=revoked` with the same warning text as a genuine record issued before revocation; the verifier never compares `issued_at` with `valid_from`, `valid_until` or `revoked_at` — same files
- Cross-language bytes: Node v26.8.2 and Go 1.26.0 results in the table in section 4; `rfc8785` 0.1.4 output matched Node's ECMAScript serialisation on every case that did not raise
- The existing "100/100" test (`test_certificate_tamper_detected`, plus eval Part C) mutates payload fields of an issued certificate to the string "TAMPERED" and checks the verifier objects — [tests/test_kisancert.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/tests/test_kisancert.py); [README.md](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/README.md)
- The browser console does not verify locally: it POSTs the certificate JSON to `/api/verify` (server-side verification) — [src/api/static/index.html](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/api/static/index.html)

### Inferences
- 100/100 under field mutation measures that SHA-256 and Ed25519 reject edits to a certificate the attacker cannot re-sign, which is guaranteed by construction. It does not test the cases above: truncation, rollback, issuer re-issue, forgery with an embedded key, key-window abuse, cross-language bytes, or Unicode normalisation. State what it measures ("no false negatives for post-issue field edits by a party without the key") instead of presenting it as overall tamper-evidence.
- The claim "a farmer or ombudsman can verify offline with only the certificate and the 32-byte public key" is true for a Python caller of `verify_certificate(cert, pubkey_hex)`; the shipped browser path is online and server-side, and a non-Python verifier would currently hit the canonicalisation problems in section 4.
- Minimal reproduction (run with `python3 -I` from the project root, in a temp ledger; imports only stdlib and `cryptography`):

```python
import sys, os, json, sqlite3, tempfile
sys.path.insert(0, ".")
from src.cert.certificate import CertificateAuthority, signed_content, _sha256_hex
from src.cert.verify import verify_chain, verify_certificate_against_registry
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

d = tempfile.mkdtemp(); db = os.path.join(d, "l.db")
ca = CertificateAuthority(db_path=db, key_dir=os.path.join(d, "k"))
certs = [ca.issue({"app_id": f"A{i}", "final_decision": "deny"}) for i in range(1, 6)]

# 1) tail truncation
c = sqlite3.connect(db); c.execute("DELETE FROM certificates WHERE seq > 3"); c.commit(); c.close()
print(verify_chain(db)["ok"])                       # True: nothing detected

# 2) outsider forgery with an embedded key
atk = Ed25519PrivateKey.generate()
pub = atk.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
f = {"seq": 99, "app_id": "FORGED", "issued_at": "2026-01-01T00:00:00+00:00",
     "payload": {"final_decision": "deny", "issuer_key_id": "zzzzzzzzzzzz"}, "prev_hash": "0"*64}
f["hash"] = _sha256_hex(signed_content(**f)); f["signature"] = atk.sign(bytes.fromhex(f["hash"])).hex()
f["issuer_pubkey"] = pub
r = verify_certificate_against_registry(f, db)
print(r["ok"], r["integrity"], r["key_status"])     # True intact unknown
```

### Gaps
- The full pipeline (model, rules) could not be run because the project's Python dependencies (pandas and others) are not installed in the system Python used here, so the real payload contents (floats, non-ASCII strings) were not inspected; the local `data/ledger.db` contains zero certificates.
- I did not test concurrent `issue()` calls. By reading the code, `_last()` then `INSERT` runs without a single transaction, so two concurrent issuers would race for the same `seq`; the `INTEGER PRIMARY KEY` would make one fail rather than fork. Not verified by execution.

## 9. Deliverable 1: What is correct and defensible

### Takeaway
The core primitives and several design choices are sound and can be defended without hedging.

### Cited Findings
- Ed25519 with deterministic nonces and non-malleable verification is a sound, FIPS-approved choice — [RFC 8032 Sections 5.1.6, 8.2, 8.4](https://www.rfc-editor.org/rfc/rfc8032.html); [Federal Register, FIPS 186-5](https://www.govinfo.gov/content/pkg/FR-2023-02-03/html/2023-02273.htm)
- Signing the digest is plain Ed25519, not the prehashed variant that RFC 8032 Section 8.5 says SHOULD NOT be used — [RFC 8032, Section 8.5](https://www.rfc-editor.org/rfc/rfc8032.html)
- A hash chain is an accepted tamper-evident construction at low volume, with the caveats in sections 1 and 2 — [Crosby & Wallach, Section 3](https://www.usenix.org/legacy/event/sec09/tech/full_papers/crosby.pdf)
- The key identifier sits inside the signed content, preventing re-attribution of an issued record to a different key id; this mirrors the rule that the key hint outside the signature must not drive security decisions — [DSSE protocol (KEYID is unauthenticated and must not be used for security decisions)](https://raw.githubusercontent.com/secure-systems-lab/dsse/master/protocol.md)
- Separating "bad signature" from "cannot check, key missing" mirrors GnuPG's status model — [GnuPG DETAILS](https://raw.githubusercontent.com/gpg/gnupg/master/doc/DETAILS)
- Recording key validity window and revocation date/reason, and reporting rather than hiding revoked-key records, matches the RFC 3161 use case of reasoning about signatures made before revocation — [RFC 3161 Section 1](https://www.rfc-editor.org/rfc/rfc3161.html)
- SHA-256 hashes are exactly what the BSA s.63 certificate asks for — [LiveLaw](https://www.livelaw.in/amp/articles/electronic-evidence-admissibility-section-63-bhartiya-saksha-adhiniyam-2023-261511)
- The author already recognised the canonicalisation problem and cited RFC 8785 in the code; the integral-float fold is directionally right (JCS does the same for `0.0`) — [src/cert/certificate.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/cert/certificate.py); [RFC 8785 Section 3.2.2.3](https://www.rfc-editor.org/rfc/rfc8785.html)

### Inferences
Defensible, short list for the report:
1. Algorithm choices (Ed25519, SHA-256) are standard and current.
2. Any post-issue edit to a certificate by someone without the key is detected (what 100/100 legitimately shows).
3. Key id bound inside the signed content; validity window, status and reason are recorded.
4. Verification needs only the certificate and a public key for a Python caller; no model or data access.
5. The verifier distinguishes malformed input from a failed check (`MalformedCertificate`), avoiding the "false accusation" failure mode the author already fixed once.
6. The chain gives ordering and detects mid-chain edits to anyone who holds a later record or a trusted head.

### Gaps
- None beyond those listed in sections 1 to 8.

## 10. Deliverable 2: Ranked weaknesses by severity

### Takeaway
Two items are outright defects that contradict the stated claims (verifier accepts an attacker-supplied key; truncation/equivocation undetected); the rest are design gaps or overclaims that a hostile examiner can reach in a few questions.

### Cited Findings
- Each item cites its evidence inline; the executed checks are in section 8 and the literature in sections 1 to 7.

### Inferences
Ranked (1 = worst):

1. **Verifier trusts a key supplied by the certificate (CRITICAL, code defect, executed).** `verify_certificate_against_registry` and `/api/verify` fall back to `issuer_pubkey` carried on the certificate and return `ok=True, integrity="intact"`; any attacker can mint a "valid" certificate under their own key. The signature check proves internal consistency only. Evidence: section 8 and [src/cert/verify.py](file:///Users/hariharansundaramoorthy/Documents/my%20projects/kisancert/src/cert/verify.py). Classic fix: a pinned or out-of-band trust anchor, as every signature verifier (GnuPG status model, DSSE KEYID rule) requires — [DSSE protocol](https://raw.githubusercontent.com/secure-systems-lab/dsse/master/protocol.md).
2. **Tail truncation, rollback and equivocation are undetectable (HIGH, confirmed by literature and by execution).** [Ma & Tsudik Section 2.2](https://dl.ifip.org/index.html/db/conf/dbsec/dbsec2008/MaT08.pdf); [Crosby & Wallach Section 2.1.2](https://www.usenix.org/legacy/event/sec09/tech/full_papers/crosby.pdf); [RFC 9162 Sections 1 and 11.3](https://www.rfc-editor.org/rfc/rfc9162.html). The issuer holds the key, so it can also delete a middle record and re-chain and re-sign the suffix. Only third-party copies or an external anchor can show it.
3. **Time and key status are not enforceable (HIGH, executed).** `issued_at` is self-asserted; the verifier does not compare it with the key window or revocation date, so a leaked key can mint backdated certificates indistinguishable from genuine ones. The registry is an editable table in the issuer's own database, with `revoked_at` set from the issuer's clock. [RFC 3161 Section 1](https://www.rfc-editor.org/rfc/rfc3161.html) names this exact use case.
4. **The "anyone, in any language, offline" claim is not currently true (HIGH for the headline claim).** Python-specific canonical bytes (`\uXXXX` escaping, `repr` floats, big ints, `default=str`, NaN allowed) differ from JS/Go for non-ASCII text, exponent-format floats and Go's HTML escaping; the shipped browser path verifies server-side. Evidence: section 4 table; [RFC 8785 Sections 3.2.2.2, 3.2.2.3, 3.2.3](https://www.rfc-editor.org/rfc/rfc8785.html).
5. **"Unattributable" is reported as "nothing was altered" (MEDIUM, conceptual).** A forger without the key lands in this state. See section 7.
6. **Key custody and registry integrity (MEDIUM).** Unencrypted PKCS8 PEM next to the DB, a duplicate legacy copy, key-registry rows editable by `UPDATE`, no out-of-band publication of the public-key fingerprint. [NIST SP 800-57 Pt 1 Rev 5, Table 1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-57pt1r5.pdf) for cryptoperiod; [IT Act s.15](https://iprmentlaw.com/wp-content/uploads/2018/02/Information-Technology-Act-2000.pdf) for why exclusive control matters.
7. **Overclaims: "like git / Certificate Transparency" and "non-repudiation" (MEDIUM, presentation).** CT's value comes from the signed Merkle head, independent monitors and witnesses; RFC 9162 itself says a log must otherwise be trusted. [RFC 9162 Section 1](https://www.rfc-editor.org/rfc/rfc9162.html); [RFC 5280 Section 4.2.1.3](https://www.rfc-editor.org/rfc/rfc5280.html) on the non-repudiation bit rename.
8. **Legal-status overreach risk (MEDIUM if claimed, none if worded carefully).** A non-certified self-managed Ed25519 key is not clearly a statutory electronic signature under IT Act ss.2(1)(ta), 2(1)(zg), 3A. Admissibility runs through BSA s.63. See section 6.
9. **No domain separation, version or ledger id in what is signed; signature over a bare digest (LOW).** Acceptable cryptographically ([RFC 8032 Section 8.5](https://www.rfc-editor.org/rfc/rfc8032.html)) but loses collision resilience and invites cross-role confusion once a second signed object type (checkpoints) is introduced.
10. **Append-only by convention, and tests that do not target the threat model (LOW to MEDIUM).** No triggers blocking `UPDATE`/`DELETE`, no single transaction around `_last()` + `INSERT`; the 100/100 test is a tautology of the primitives (section 8).
11. **Chain rather than Merkle tree (LOW at this scale).** O(n) membership proof. [Crosby & Wallach Section 3](https://www.usenix.org/legacy/event/sec09/tech/full_papers/crosby.pdf).

### Gaps
- Severity ordering is my judgement; the ordering between items 2 and 4 depends on whether the examiner cares more about the integrity claim or the portability claim.

## 11. Deliverable 3: Ranked improvements with effort (1 to 8 h each)

### Takeaway
Single best bang for the buck: anchor a signed checkpoint (RFC 3161 token from a free TSA plus a public git repo, optionally OpenTimestamps), about 3 to 5 hours. It addresses truncation, rollback, equivocation and backdating together and turns "like CT" into a defensible statement. The cheapest high-value fix overall is the verifier trust-anchor bug, 1 to 2 hours.

### Cited Findings
- Technical basis for each item is cited in sections 1 to 8; key anchors: [RFC 3161 Section 1](https://www.rfc-editor.org/rfc/rfc3161.html), [FreeTSA](https://www.freetsa.org/index_en.php), [OpenTimestamps client](https://github.com/opentimestamps/opentimestamps-client/blob/master/README.md), [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html), [PyPI rfc8785](https://pypi.org/project/rfc8785/), [DSSE](https://raw.githubusercontent.com/secure-systems-lab/dsse/master/background.md), [GnuPG DETAILS](https://raw.githubusercontent.com/gpg/gnupg/master/doc/DETAILS), [C2SP tlog-witness](https://raw.githubusercontent.com/C2SP/C2SP/main/tlog-witness.md).

### Inferences
Ranked by value for effort (hours are my estimates):

| # | Improvement | Effort | Closes weakness | Notes |
|---|---|---|---|---|
| 1 | Fix the trust anchor in the verifier: never return `ok=True` on a key taken from the certificate; require a pinned key or a registry entry; unknown key means UNVERIFIED; apply the same in `/api/verify`; add a test that the forgery in section 8 is rejected | 1.5 to 2 | W1 | Do first; it is an embarrassing bug rather than a design debate |
| 2 | **Anchored signed checkpoints (best bang for the buck)**: checkpoint {ledger_id, seq, head, time} signed with a context prefix, appended to `checkpoints.jsonl` plus hash-only `index.csv`, pushed to a public repo, RFC 3161 token from FreeTSA per checkpoint, daily `ots stamp`; verifier option that checks the chain from a certificate to the latest checkpoint and reports "anchored at T" | 3 to 5 | W2, W3 (time), W7 | Steps in section 3; add a second TSA if one is available |
| 3 | Adopt RFC 8785 via `rfc8785` and add `canon` version inside the signed content; reject NaN, Infinity, floats out of range, unsafe ints; remove `default=str`; differential test Python vs Node vs Go on a corpus including Tamil, Hindi, em dash, `<>&`, tiny and huge floats | 2 to 3 | W4 | First run old-vs-JCS over the ledger; keep `legacy-0` path for existing hashes |
| 4 | Enforce key window and revocation order in the verifier: require `valid_from <= issued_at`, and for revoked keys accept as "before revocation" only if an anchor/TSA time earlier than `revoked_at` exists; otherwise show "cannot establish that this was issued before the key was revoked" | 2 | W3 | Needs #2 for credible time; publish the key manifest in the anchoring repo so the registry is not only in the issuer's DB |
| 5 | Re-label states (VERIFIED / VERIFIED-WITH-WARNING / BAD / UNVERIFIED / MALFORMED); delete the "nothing was altered" sentences | 1 | W5 | Pure wording and a few lines of logic; explains clearly in the UI |
| 6 | Key custody: passphrase-encrypt the PEM (key from environment), remove the duplicate `issuer_ed25519.pem`, dedicated OS user, publish the public-key fingerprint in the repo, printed report and certificate QR; optional offline root key signing a key manifest | 2 to 3 | W6 | KMS is optional (AWS Nov 2025 and GCP both support Ed25519); mention as the production path |
| 7 | Sign canonical bytes (or context-prefix the digest), include `ledger_id` and `canon` in the signed content, version the signature scheme | 1 to 1.5 | W9 | Needs a `sig_scheme` field to keep old records verifiable |
| 8 | Ship the signed bytes (`signed_b64`) and verify-then-parse, JWS/DSSE style; browser verifier using WebCrypto/`tweetnacl` for real offline verification | 3 to 5 | W4 (stronger), headline claim | Makes "offline in any language" demonstrably true; do after #3 or instead of it |
| 9 | Test suite aimed at the threat model: RFC 8032 Section 7.1 vectors, truncation/rollback/fork/strip-signature/swap-key tests, property-based fuzz of canonicalisation, cross-language corpus | 2 to 3 | W10 | Reuse the scripts' ideas in section 8; report as "threat-model tests" |
| 10 | SQLite triggers `BEFORE UPDATE/DELETE ... RAISE(ABORT)` on `certificates`, `BEGIN IMMEDIATE` around issue | 1 | W10 | Prevents accidents and casual tampering, not a key-holder; say so |
| 11 | Report wording: replace "like CT" with the precise sentence in section 2, drop "non-repudiation" or define it narrowly, add the legal paragraph and a pre-filled BSA s.63 certificate template using SHA-256 | 0.5 to 1.5 | W7, W8 | Free and effective |
| 12 | Stretch: move to a Merkle tree (RFC 9162 Section 2.1) and/or submit checkpoints to a witness network (Sigsum) | 6 to 10 | W11, W2 (stronger) | Future-work slide, not needed for defence |

### Gaps
- Effort figures assume one developer who knows the codebase; the TSA and Bitcoin-confirmation latencies (hours) are elapsed time, not working time.

## 12. Deliverable 4: Five hostile examiner questions with concise accurate answers

### Takeaway
These are the five questions a hostile examiner is most likely to land on this layer; each answer is built to be true under the current code or true after the quick fixes, and the answers say which.

### Cited Findings
- Each answer's support is cited in the preceding sections; the most load-bearing are [Ma & Tsudik Section 2.2](https://dl.ifip.org/index.html/db/conf/dbsec/dbsec2008/MaT08.pdf), [RFC 9162 Sections 1 and 11.3](https://www.rfc-editor.org/rfc/rfc9162.html), [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html), [IT Act ss.2(1)(ta), 2(1)(zg), 3A](https://iprmentlaw.com/wp-content/uploads/2018/02/Information-Technology-Act-2000.pdf) and [LiveLaw on BSA s.63(4)](https://www.livelaw.in/amp/top-stories/supreme-court-rejects-challenge-to-s634-bsa-mandating-hash-value-disclosure-for-electronic-evidence-535950).

### Inferences
**Q1. "Can the operator delete the last ten certificates, or quietly re-issue one, and would your verifier notice?"**
As built today, no. A hash chain makes every valid prefix valid, and the issuer holds the signing key, so it can also re-chain and re-sign. I reproduced both against the code. Detection needs someone else to hold a later record or a published head. Each farmer's own certificate is such a copy (two different signed records for the same `seq` are proof of equivocation), and with the anchoring step (signed checkpoints, a public repo and an RFC 3161 timestamp, plus OpenTimestamps) the operator cannot retract anything before the last anchored head without publishing a contradiction. The residual window is the interval since the last checkpoint. (Ma & Tsudik 2008; Crosby & Wallach 2009; RFC 9162 Section 11.3.)

**Q2. "You say this is like Certificate Transparency. Is it?"**
It shares the idea of an append-only, signed, hash-linked log. It lacks the parts that make CT checkable by outsiders: a Merkle tree with inclusion and consistency proofs (RFC 9162 Sections 2.1.3 and 2.1.4), a signed tree head that monitors and auditors fetch and compare, and gossip or witnesses, which RFC 9162 itself calls "an active area of research", warning that otherwise each log must be treated as a trusted third party. A chain is a reasonable simplification at our volume (Crosby & Wallach say chains suit low event volumes) and costs us compact proofs. The accurate description is "a signed hash-chained ledger with externally anchored checkpoints"; CT is the inspiration, not the equivalent.

**Q3. "Would a verifier written in JavaScript or Go compute the same hash for a certificate with Tamil text?"**
Not with the original canonicaliser. Python escapes non-ASCII as `\uXXXX`; JavaScript and Go emit the characters, and floats like `0.00001` or integers above 2^53 also serialise differently (I ran Node 26.8.2 and Go 1.26 to confirm). RFC 8785 (JCS) fixes the number, string and key-order rules, a maintained Python implementation exists, and the change is one function plus a version field. JCS deliberately does not normalise Unicode, so Tamil text is fixed to one form (for example NFC) at ingestion. For maximum robustness the certificate can also carry the exact signed bytes so that a verifier hashes them before parsing.

**Q4. "What stops me from forging a certificate with my own key, and what does `unattributable` mean?"**
Under the old code, the fallback to the key on the certificate let such a forgery return `ok`; the fix is a pinned or out-of-band trust anchor so a certificate can never vouch for its own key. A hash that matches proves nothing against an adversary, who can recompute it; the forger's output is exactly "hash matches, signature does not verify under a trusted key". So that state is reported as UNVERIFIED (like GnuPG's missing-key error), not as "nothing was altered", and only a signature under a pinned key, with an acceptable key status at issue time, earns VERIFIED.

**Q5. "Is this a legally valid electronic signature in India, and does it give non-repudiation?"**
We do not claim statutory electronic-signature status. The IT Act defines electronic and digital signatures through a subscriber who holds a certificate (s.2(1)(zg)) and, for s.3A, a Second Schedule technique (currently Aadhaar/e-KYC based, per secondary sources); a self-managed Ed25519 key does not obviously fit either, and a CCA-licensed DSC or Aadhaar eSign would be the route to that. What the ledger gives is integrity evidence for an electronic record whose admissibility runs through BSA s.63, whose certificate requires a hash value (SHA-256 is accepted); the Supreme Court upheld s.63(4) on 22 May 2026. As for "non-repudiation": the signature proves that the holder of the key signed the record; the issuer is the auditor, not the lender, so it proves nothing about the lender's own act; it proves nothing about time unless anchored; and exclusive control of the key is the condition (IT Act s.15) that our key storage must meet.

**Also expect (one line each):**
- "Why sign the hash and not the document?" It is plain Ed25519 over a 32-byte message, not the discouraged Ed25519ph (RFC 8032 Section 8.5); it relies on SHA-256 collision resistance, so we add a context prefix or sign the canonical bytes directly.
- "What does 100/100 tamper detection show?" That post-issue edits by someone without the key are rejected, which follows from SHA-256 and Ed25519; it does not cover truncation, forgery with an embedded key, time or portability, which are covered by the threat-model tests.
- "Who verifies offline?" A Python caller with the certificate and a pinned public key today; the browser path is server-side; true offline verification in any language is the signed-bytes envelope.

### Gaps
- Legal answers (Q5) are not legal advice; the BSA primary text and the current Second Schedule were not read (section 6 Gaps), so have a supervisor or counsel check the exact phrasing before it goes into the report.
