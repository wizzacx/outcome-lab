# Minimum disclosure: who needs to see what?

**Local supplemental experiment, 2027-01-01, pending publication and CI.** AI-assisted research; no independent organizations, human review, full conformance, production security or actual private records.

## Abstract
Existing SD-JWT can disclose a subset of signed evidence without returning to the issuer. In two local matched runs of a synthetic reservation and invoice, full signed evidence, freshly issuer-projected signed evidence, and selective disclosure each scored 56/56 under a common strict appraiser. SD-JWT and issuer projection disclosed four business fields instead of nine; projection used less wire space. All three confirmed false claims from a deliberately dishonest trusted witness in separate post-score controls. A valid signature is not an independent proof of service fulfillment.

## Question and prior art
[RFC 9901](https://www.rfc-editor.org/rfc/rfc9901.html) defines salted selective disclosures and optional key binding. Its application profile must require necessary claims, freshness and the appropriate issuer. [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) addresses JWT validation and audience. We exercised the [pinned Python reference implementation](https://github.com/openwallet-foundation-labs/sd-jwt-python/tree/c5fda017d15e65a6c61a31e696bcdbdab2966b1e), not a conformance claim. The 2024 tag v0.10.4-1 predates the final RFC. Current pinned source (2026-08-17) identifies itself as version 0.10.4; all 38 upstream tests passed after installing its CLI. The initial unscored test setup lacked CLI scripts; failure and correction recorded.

## Method
Freeze [plan](PLAN.json) and [source hashes](design.sha256) in local commit before scoring. Two 84-case runs execute all 14 modes × two domains × three arms. A separate actual loopback HTTP process serves synthetic records; a local witness receives actual bytes. All arms use the same agreement-derived predicate, known ES256 issuer and holder keys, exact agreement digest, expected audience/nonce, key-binding signature and prefix hash, validity periods, and a one-use challenge set. The set is local memory, not durable cross-verifier replay prevention. Full and projected JWTs use actual JWS and holder binding; the SD arm uses actual upstream issuer/holder/verifier plus explicit flat profile checks (including unmatched disclosure rejection, issuer freshness and nonce consumption). No arbitrary nested disclosure claim. Projection signs only required fields at issuance; this is a competent existing privacy comparison, not a weak full-disclosure-only baseline. The witness attests the observed facts; verifier recomputes the predicate, not an assertion that the result was valid. A missing critical fact holds. Disposable keys and challenge values are synthetic, and cannot authorize any real service.

## Results
| Measured across both fresh runs | Full signed | Issuer-projected | SD-JWT |
|---|---:|---:|---:|
| Correct final dispositions | 56/56 | 56/56 | 56/56 |
| Confirmed | 4 | 4 | 4 |
| Held, necessary fact missing | 4 | 4 | 4 |
| Invalid signed semantic result/agreement | 8 | 8 | 8 |
| Rejected authenticity/freshness/context/replay | 40 | 40 | 40 |
| False confirmations within frozen matrix | 0 | 0 | 0 |
| Plaintext business claims in each valid presentation | 9 | 4 | 4 |
| Extraneous business claims in each valid presentation | 5 | 0 | 0 |
| Median valid compact presentation bytes (4 per arm) | 1265.5 | 1064.5 | 1866.5 |

Actual 56 paired HTTP observations; 168 final decisions; all 168 fresh public-key appraisals reproduced dispositions at recorded challenge time, not new trials. The repeat metrics and replay lists byte-match. Replay cases include first-use confirmations before deliberately repeated rejection; only final decisions scored. The valid-case size includes issuer and holder binding, not HTTP overhead or transport headers. These fixed field sizes are descriptive, not population performance estimates.

Two separate property probes observed one issuer SD-JWT reused for two audience-specific presentations with different revealed attributes, without re-signing at issuer. Identical issuer JWS remained linkable. Two separately signed issuer projections can supply both if known in advance, smaller for these facts. The synthetic four-digit unsalted hash was recovered by 10,000 guesses in both runs; the actual 16-byte salted commitment had zero matches under the same value search and one fixed incorrect salt guess. This is a bounded demonstration, not a cryptographic security proof.

Bare pinned reference accepted expired issuer claims, an unmatched disclosure under fresh valid holder binding, and repeat calls with same expected nonce; it also accepted no holder binding if caller omitted required context. The explicit application gate rejected all those probes. This is implementation/application behavior, not a claim of a flaw in RFC 9901. Do not deploy the bare reference as a production verifier.

## Negative control after scoring
A separate raw-data cross-check verified 260 disclosed claim values against actual observed HTTP values. Then a dishonest trusted witness deliberately signed a matching state despite the actual observed state being wrong. All **12/12** controls confirmed relative to the signed facts and were false relative to the actual response. This is not counted in the frozen matrix because its trust model assumes the witness reports the observed facts. No signed credential alone proves the witness was truthful. Independent observation or an independently trusted attestation/proof of the agreed predicate remains necessary.

## Discussion and limitations
Existing standards already provide minimum disclosure. SD-JWT adds holder-chosen revelation after issuance, not a new transaction primitive, zero-knowledge predicate proof, or unlinkability. Issuer projections match disclosure minimization and are smaller in this bounded comparison; they require the issuer to sign desired projections, which can be preissued. Hiding a required input prevents independent predicate appraisal; hold rather than accept a witness's Boolean assertion. Public contract digest can itself leak low-entropy information; use a carefully designed commitment and appropriate trust model. These are synthetic local signed facts with an agreed public subset, not real data, private business settlement, live revocation, independently administered witness or secure current-age audit. No actual privacy of a real person is claimed. No durable or federated nonce consumption, issuer status/revocation or pairwise unlinkability is demonstrated.

## Reproduce
From pinned base clone, add this directory, install Python 3.12 and requirements, and verify frozen source. Use fresh outputs:
```sh
python -m venv .venv
. .venv/bin/activate
pip install -r research-design/selective-evidence/requirements.txt
sha256sum -c research-design/selective-evidence/design.sha256
python research-design/selective-evidence/run.py run /tmp/privacy-run
python research-design/selective-evidence/run.py audit /tmp/privacy-run
python research-design/selective-evidence/probes.py /tmp/privacy-probe.json
python research-design/selective-evidence/postscore.py /tmp/privacy-run /tmp/privacy-postscore.json
```
[Summary](summary.json), [run 1](results/metrics.json), [run 2](results-repeat/metrics.json), [provenance](provenance.json). Public-only replay is historical appraisal with recorded time and challenge, not current authorization. Scope and primary outputs frozen; post-score probes separately labeled. No role private keys exported. Publication and independent assessment pending.

## Next acceptance test
Select independent evidence sources and privacy-preserving proof only where contract inputs genuinely must remain hidden. Compare existing status/revocation and proof systems, not a new signature format. Independent consenting operators and actual integration cost remain indispensable; no foundational technology gap is established.
