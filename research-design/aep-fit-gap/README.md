# AEP v1.0.3: fit-gap and reproducibility supplement

**Verdict:** AEP narrows the candidate gap. Neither a signed lifecycle record nor the address-consistency check is a novel primitive. Its released retail fulfillment format does not truthfully express the observed onsite booking data. AEP's own editors already identified this limitation and deferred a service-fulfillment artifact to 1.0.4.

## Methods and measured results

Pinned upstream main revision `7a054435b846d25f7ad6c10acae0f908ddcda03f`; the specification and vector files are byte-identical to the final release tag `5b2c29beaa5a76e252554a6115319c19526a1cc6` (checked by git diff). After unscored upstream vector smoke checks, the local Git design was frozen at `c9823740cefb0dac3df5a4bf0f3da6f687bd725b`, implementation frozen at `9b0a3960460801bc4f1590e90887ecef06e77bdb`, and retrospective fit audit frozen at `4ba56f6823de0274505d874d490cf36feff9cd4f`. These were local commits made before execution, not externally timestamped preregistrations.

### Actual cryptographic reproduction

The upstream Python checker passed both published snapshots: v1.0.3 genesis, 7 chained artifacts and 6 canonicalization cases; rc.2 genesis, 8 chained artifacts and 5 canonicalization cases. Only 3 of the 13 vector classes listed in §6.3 are published in the final version, not complete AEP conformance.

The paired 8-case matrix changes the final shipment record's delivery hash, asserted match flag and validity of the signature, retaining the original pre-seal chain and using the upstream **synthetic** deterministic key for re-signing. The actual upstream `check_artifact` verifies canonical bytes, SHA-256, hash links and Ed25519; it is not the full §5 procedure. The second arm adds the consistency rule in §3.7, not a new Outcome Commons algorithm.

| Measured property | Integrity check | Integrity + existing AEP rule |
|---|---:|---:|
| Signed inconsistent claims accepted | 2/2 | 0/2 |
| Signed consistent claims retained | 2/2 | 2/2 |
| Altered records with stale signatures accepted | 0/4 | 0/4 |

The original positive control passed; the unsigned content change failed. Both runs' rows matched exactly. One legitimately nonmatching address was retained as a consistent **negative** signal, not rejected as a false claim. Neither arm establishes the actual physical address. See [raw rows](results/raw.json), [metrics](results/metrics.json), [upstream output](results/upstream-check.json) and [provenance](results/provenance.json).

### Released-format fit against actual existing booking records

This is a retrospective representability audit, not new network transactions or a full schema validator. We select every nonseed durable row in the immutable EXP-043 PostgreSQL trace from both mapping arms (24 per arm, 48 total); five requirements are checked as *truthfully applicable shipment details*, not simply non-null strings. The actual booking rows derive from equipment-reservation contracts with resource, interval and active state, not parcel transportation. The original upstream parcel vector provides a positive field-presence control.

| Measured property | Result |
|---|---:|
| Required shipment-shaped fields present in parcel control | 5/5 |
| Recorded nonseed durable reservations | 48 |
| Reservations with all five truthful shipment values | 0/48 |
| Prior test's false pickup assertions blocked | 6/6 |
| Prior test's missing observations held | 6/6 |
| Prior test's tampered observations blocked | 6/6 |
| Actual pickup verified | 0/48 |

Each of the five fields is missing or inapplicable in these records: shipping hash, carrier, tracking identifier, delivery hash, and address match. We do **not** pad them with fictitious carrier values. An alternative evidence envelope can carry the booking, but booking is not handover. The 48 records overlap constructed scenarios across two mapping arms and are not independent business samples. See [fit rows](results/fit-raw.json), [fit metrics](results/fit-metrics.json), and [EXP-043 trace](../../experiments/EXP-043-v1/semantic-reservation-trace.json).

## Architecture decision and next acceptance gate

- **Reuse AEP** (or a compatible evidence adapter) for applicable cross-protocol audit/dispute evidence; do not invent a replacement hash chain. Investigate privacy and key custody independently.
- **Do not claim the service format as our novelty.** AEP already documents the limitation and a proposed extension. AEP §3.9.21 also supports pre-execution attestation, but does not prescribe execution or settlement gating. Our candidate is the measurable value of composing agreed terms, authority-bound durable effects, and independently observed contract-specific outcomes.
- Compare the forthcoming AEP service artifact where it exists, and a capable current UBL Order/OrderResponse + domain handover evidence + in-toto signed-predicate baseline. Both arms must handle booking/not-due, confirmed handover, cancellation, no-show, provider-only completion, and missing/contradictory observations. Measure truthfully representable events, correctness, unknown rate, reviewer agreement, onboarding and maintenance minutes, code changes, and overhead. Use independently controlled operator evidence; an internal scheduler is insufficient. This has not been run. Existing EXP-041 verifies UBL document structure, not a complete cross-business flow.
- Keep actual revocation-at-effect and separate administration as active gates. An audit chain cannot enforce merchant commitment or prevent a write; evidence about a write is distinct from authority to perform it.

## Reproduce

From the repository root (Python 3.12+, cryptography 50.0.0; no paid API):
```sh
git clone https://github.com/A-Comm-Tech/a-comm-evidence-protocol.git /tmp/aep
git -C /tmp/aep checkout 7a054435b846d25f7ad6c10acae0f908ddcda03f
python -m pip install cryptography==50.0.0
PYTHONDONTWRITEBYTECODE=1 python research-design/aep-fit-gap/run.py /tmp/aep /tmp/aep-results
python research-design/aep-fit-gap/fit.py /tmp/aep /tmp/aep-results
cmp /tmp/aep-results/metrics.json research-design/aep-fit-gap/results/metrics.json
cmp /tmp/aep-results/fit-metrics.json research-design/aep-fit-gap/results/fit-metrics.json
```
Local raw JSON, config, environment, source hashes and exact upstream checker output are retained. Test-key bytes are not redistributed; upstream vectors provide public synthetic keys. No user records, payments, physical handovers, actual independent businesses, production safety, full AEP conformance, human time measurements, new standard or peer review are demonstrated. AI-assisted implementation and analysis; no independent human review yet.

## References

- [AEP final v1.0.3 release](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/releases/tag/v1.0.3).
- [Pinned specification](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/blob/7a054435b846d25f7ad6c10acae0f908ddcda03f/spec/aep-v1.0.3.html), §§3.5, 3.7, 3.9.21, 4, 5, 6.3 and Appendix D.
- [Pinned vector inventory](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/blob/7a054435b846d25f7ad6c10acae0f908ddcda03f/vectors/README.md) and [checker](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/blob/7a054435b846d25f7ad6c10acae0f908ddcda03f/vectors/tools/gen_vectors.py).
- [Pinned disposition log, I20/I65/D66](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/blob/7a054435b846d25f7ad6c10acae0f908ddcda03f/COMMENT-ROUND.md); [rental issue #20](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/issues/20), [in-person services issue #65](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/issues/65).
- [EXP-043 reservation study](../../case-studies/EXP-043-v1/index.md) and [EXP-041 standards probes](../EXP-041-v1/README.md).
