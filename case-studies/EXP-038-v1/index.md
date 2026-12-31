# EXP-038 rev 1 — Close the merchant commitment and receiver authorization boundary

**Date:** 2026-12-31 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+closed-kernel-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can an authorized client bypass merchant acceptance, or can two conflicting grants both be accepted when the requests overlap? This experiment compares legacy-fixture with closed-kernel under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 42–42 correct decisions per repeat out of 42 matched cases. All actors ran on one host under one administrator. The observer reads the local receiver store and is evidence of recorded effects only, not externally independent fulfillment. A legacy success reply is not proof that two physical effects occurred. There is no actual payment, cumulative wallet, revocation, remote organization, externally observed business service, carrier proof, or standards conformance. Real request overlap is recorded, but schedules are not random samples of business traffic. The separate official SDK merchant path has not yet adopted this kernel.

## 1. Introduction
Can an authorized client bypass merchant acceptance, or can two conflicting grants both be accepted when the requests overlap?

Hypothesis: Role-bound signed commitments and an atomic check-and-write ledger should prevent uncommitted or conflicting receiver acceptance without changing AI clients.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
Established JWT guidance supports algorithm and recipient pinning, explicit token types and separate validity rules. Rich authorization requests inform narrow authority semantics, but this is a synthetic signed grant profile rather than an OAuth server. SQLite transactions provide serialized writes and a durable unique record, not global distributed settlement. The historical fixture is a reproducible regression comparator, not a capable industrial baseline. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Run the immutable historical fixture and a hardened candidate as separate actual HTTP merchant and receiver processes. Freeze matched invalid scenarios and overlapping competing grants. Determine the winning grant from the durable merchant row, then race both grants at the receiver with the winning receipt. Audit observed call and return times, signed grants and receipts, exact durable rows and independent local observer signatures. The positive control repeats the same authorized commitment and effect.

**Assumptions:** Synthetic role keys are separately generated but share a host administrator. The merchant signing capability is trusted to sign only the durable chosen commitment. The receiver accepts the corresponding signed proof and bound delegation only. Identity, time and trust anchors are pinned by the test harness.

**Data:** Two fixed synthetic service domains, eight direct HTTP scenarios and 34 simultaneous conflicting authorization pairs per group followed by paired receiver attempts. Actual historic fixture and hardened live implementation.

**Fixture generation:** python run.py --implementation . --legacy legacy_service.py --output NEW_DIR

**Baseline / candidate:** legacy-fixture / closed-kernel. Conditions: digital-build, equipment-reservation. Repeats: 3. Seeds: 38001, 38002, 38003. Deterministic: False. Model settings: None; deterministic request construction, actual concurrent scheduling; PyJWT 2.13.0 / cryptography 50.0.0 and SQLite..

**Frozen gate:** condition digital-build; policy closed-kernel; minimum correct 42, maximum false approvals 0, maximum false rejections 0, maximum deferrals 0 per repeat.

**Environment:** Linux 6.18.64; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB, runtime Python 3.12.16; SQLite 3.55.0; PyJWT 2.13.0; cryptography 50.0.0, model Not applicable, deterministic code, compute cost No metered service or financial transaction; elapsed 22241 ms. Log provenance: Captured from local synthetic loopback run and host readouts; raw timing in kernel-trace.json.

Reproduction command: `python -m pip install -r kernel-requirements.txt; python run.py --implementation . --legacy ../EXP-033-v1/service.py --output NEW_DIR`. Reported source commit `263956d8eab49f17f52fd5a15c1455f965539bdb`; reported frozen design commit `263956d8eab49f17f52fd5a15c1455f965539bdb`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| digital-build | legacy-fixture | 1 | 42 | 1 | 41 | 0 | 3 | 39 | 0 | 0 |
| digital-build | legacy-fixture | 2 | 42 | 1 | 41 | 0 | 3 | 39 | 0 | 0 |
| digital-build | legacy-fixture | 3 | 42 | 1 | 41 | 0 | 3 | 39 | 0 | 0 |
| digital-build | closed-kernel | 1 | 42 | 1 | 41 | 0 | 42 | 0 | 0 | 0 |
| digital-build | closed-kernel | 2 | 42 | 1 | 41 | 0 | 42 | 0 | 0 | 0 |
| digital-build | closed-kernel | 3 | 42 | 1 | 41 | 0 | 42 | 0 | 0 | 0 |
| equipment-reservation | legacy-fixture | 1 | 42 | 1 | 41 | 0 | 3 | 39 | 0 | 0 |
| equipment-reservation | legacy-fixture | 2 | 42 | 1 | 41 | 0 | 3 | 39 | 0 | 0 |
| equipment-reservation | legacy-fixture | 3 | 42 | 1 | 41 | 0 | 3 | 39 | 0 | 0 |
| equipment-reservation | closed-kernel | 1 | 42 | 1 | 41 | 0 | 42 | 0 | 0 | 0 |
| equipment-reservation | closed-kernel | 2 | 42 | 1 | 41 | 0 | 42 | 0 | 0 | 0 |
| equipment-reservation | closed-kernel | 3 | 42 | 1 | 41 | 0 | 42 | 0 | 0 | 0 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 42–42 across 3 repeats, arithmetic mean 42.000, sample SD 0.000 (descriptive only).
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000, sample SD 0.000 (descriptive only).
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000, sample SD 0.000 (descriptive only).
- Primary candidate deferrals: range 0–0 across 3 repeats, arithmetic mean 0.000, sample SD 0.000 (descriptive only).

Uncertainty method recorded: Constructed cases and descriptive observed races; repeat identifiers do not make scheduling independent or random. No population inference.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Merchant commitment and receiver authorization

| Policy | Race pairs | Double commit accept | Losing receiver accept | Invalid direct attempts | Invalid effects | Valid retry effects | Winning race effects |
|---|---:|---:|---:|---:|---:|---:|---:|
| legacy-fixture | 204 | 70 | 204 | 42 | 30 | 6 | 204 |
| closed-kernel | 204 | 0 | 0 | 42 | 0 | 6 | 204 |

Each pair includes actual overlapping merchant requests and competing receiver invocations. The stored winning grant determines the valid receiver path. The auditor independently checks signed role evidence and durable state. Legacy double success does not imply two persisted effects; observer signatures attest to recorded local rows, not fulfillment or organizational independence.

## 5. Limitations and threats to validity
All actors ran on one host under one administrator. The observer reads the local receiver store and is evidence of recorded effects only, not externally independent fulfillment. A legacy success reply is not proof that two physical effects occurred. There is no actual payment, cumulative wallet, revocation, remote organization, externally observed business service, carrier proof, or standards conformance. Real request overlap is recorded, but schedules are not random samples of business traffic. The separate official SDK merchant path has not yet adopted this kernel. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Use a formal state model and an independent concurrent-history checker, standard canonicalization and richer portable authorization. Connect the hardened commitment to the existing contract-derived verifier and distinguish enforcement, evidence validity and fulfillment. Evaluate independently implemented services and actual procurement and transparency standards before asserting a gap.

## 8. Reproducibility and artifact inventory
Original source license declaration: Original software Apache-2.0 to the extent held by Mayank Badole; upstream UCP source and license retained; separate dependencies under their own licenses. Synthetic test-only public keys and short-lived test tokens only.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-038-v1/manifest.json); SHA-256 `eb0598f666cfcae4f2963387711b6a40a5f1721ff7dbdbaf506f7341043ec384`.

- [PLAN.md](../../experiments/EXP-038-v1/PLAN.md) · SHA-256 `5731d4f2bb35d5f668309be826c32e33b3da7932f30f7406702ce8d3d457fc48`
- [UCP-LICENSE.txt](../../experiments/EXP-038-v1/UCP-LICENSE.txt) · SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`
- [client.js](../../experiments/EXP-038-v1/client.js) · SHA-256 `d93b6d5d781dabc0251fe0fa524837cbc443a66b695a23d60f6ca355bb44082f`
- [client.py](../../experiments/EXP-038-v1/client.py) · SHA-256 `6bf5ac8368d212c07c4a14e002d767771e9c108d7427fdd3d0abca081b324d6e`
- [config.json](../../experiments/EXP-038-v1/config.json) · SHA-256 `ef9c98c16c9f1b24cd424e4ca145a918818572b50bc8986e6aa49683a1098903`
- [fixtures.json](../../experiments/EXP-038-v1/fixtures.json) · SHA-256 `823af577632250ff517065aebd8e7e339c08ba53d4394548a0b2fcd4e97a144f`
- [hardware.json](../../experiments/EXP-038-v1/hardware.json) · SHA-256 `a5c15a492ac10a220d8d6dde71f9d012e9b336e6603d4cd74095c37667dd8705`
- [kernel-requirements.txt](../../experiments/EXP-038-v1/kernel-requirements.txt) · SHA-256 `e4632f19f0d1954c7b82d7a3fe1fef43a43fc3fa2388e839f46b17d24ace4a67`
- [kernel-trace.json](../../experiments/EXP-038-v1/kernel-trace.json) · SHA-256 `42e09669d715e7e5cc90c5180d29586d752f256734adb609114afc39260b7a65`
- [metrics.json](../../experiments/EXP-038-v1/metrics.json) · SHA-256 `06d666fbc11c33c0f4593f912080612427d02a1470658285670576d4dd35500b`
- [record.json](../../experiments/EXP-038-v1/record.json) · SHA-256 `b5bc5f7d3cfd9394f5f2d5f994a1e952e7fabefb53053c5ae8e3e116a5b23ff5`
- [results.jsonl](../../experiments/EXP-038-v1/results.jsonl) · SHA-256 `9ad81371470d3cee9d156497838e3334a53f113604097b2ee841caf5ac40402b`
- [run.py](../../experiments/EXP-038-v1/run.py) · SHA-256 `2307c7f54d469ef76025d306dc57b94594e311062b3f2a003325d86500274aaa`
- [service.py](../../experiments/EXP-038-v1/service.py) · SHA-256 `51d7fc6e6f653d635e726e0485b4c9a1519da9a6603363531bff2bc6a42d7d96`
- [trust_kernel.py](../../experiments/EXP-038-v1/trust_kernel.py) · SHA-256 `86f0f74f5bb4a4691ded9e24ff57bdc1f145e8f80086a8b1f33db4412054b409`
- [ucp_negotiation.py](../../experiments/EXP-038-v1/ucp_negotiation.py) · SHA-256 `e2c48bab34312c5e049a3130d5b5e491130d6bc0e2f1697305de6012cdf8eec0`

## 9. References
1. JWT Best Current Practices — https://www.rfc-editor.org/rfc/rfc8725.html
2. OAuth Rich Authorization Requests — https://www.rfc-editor.org/rfc/rfc9396.html
3. SQLite Transaction Control — https://www.sqlite.org/lang_transaction.html
4. PyJWT API reference — https://pyjwt.readthedocs.io/en/stable/api.html

## 10. Artifact checklist
| Item | Status |
|---|---|
| Scoped question, baseline and preregistered gate | Present in submitted artifacts; original freeze timing not independently authenticated |
| Actual case-level observations and exact numeric claims | Recomputed, matched original metrics, matched case populations |
| Configuration, environment, source and input hashes | Manifest-checked |
| Uncertainty and repetition | Explicit recorded method; descriptive statistics only |
| Invalid data, deferrals and negative result | Retained; gate status computed |
| Ethics/privacy/license | Sanitized-authorized attestation; pattern scan only; not a guarantee |
| Independent reproduction / peer review | Not established |
| Author assistance | Automated deterministic case-study generation; narrative metadata may be AI-assisted |
