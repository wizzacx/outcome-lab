# EXP-046 rev 1 — Governed mapping publication, revocation and cancellation

**Date:** 2026-12-31 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+governed-mapping-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can an existing secure update framework distribute approved mapping policies, while the resource enforces application-specific lifecycle boundaries? This experiment compares direct with bridge under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 7–7 correct decisions per repeat out of 7 matched cases. Synthetic local reservation and one administrator. Both distribution clients use the same reference library and trust bootstrap; distinct targets signers are not independent organizations. Application epoch rejects old policy bytes even when their transport metadata is valid. Mapping revocation is not access-token revocation and does not cancel existing bookings. The cancellation operation uses a synthetic expressly permitted policy, not real legal or financial settlement. No network partition, external OAuth identity, external independent evidence, pickup, production service or general TUF conformance claim. Crash is deliberately injected after commit with actual child termination. No novelty or measured integration cost established.

## 1. Introduction
Can an existing secure update framework distribute approved mapping policies, while the resource enforces application-specific lifecycle boundaries?

Hypothesis: The existing reference update client should reject unauthorized target changes, old metadata and expired metadata. Additional business-policy rules should prevent a signed but semantically older policy and stale pending effects, preserve recorded reservations, and permit explicitly authorized cancellation and recovery.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
The Update Framework secures trusted content distribution and updates; business semantics of policy objects remain application specific. OAuth revocation and introspection define access-token lifecycle services; this test does not implement them. PostgreSQL exclusion and transactional locking are existing techniques. Digital receipts prove resource records, not physical outcomes. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Create actual threshold-signed target metadata using the upstream TUF library, loopback HTTP repository, and separately persisted direct and bridge client trust caches. Compare matched update faults with the same real upstream Updater. Resource application installs verified target policy under a transaction lock, with independent epoch monotonicity and exact mapping pin. Issue distinct signed authority and merchant receipts, actual PostgreSQL effect requests from child processes, terminate one immediately after commit and before output, then retry and check signed resource state. Explicitly revoke pending map effects, preserve prior commitments, issue fresh operation-specific cancellation grant and release a slot before booking it again.

**Assumptions:** Trusted root provisioned out of band; target threshold requires distinct keys under one administrator. Signed current policy expires; refresh failure makes new effects unavailable. Existing accepted exact contract and receipt remain unchanged. Resource locks serialize policy application and writes within one database. Synthetic cancellation terms permit a separate signed grant.

**Data:** Seven paired TUF update cases per repeat, both clients use actual reference Updater and loopback HTTP. Separate twenty-one-step resource lifecycle with verified signed policy epochs, actual PostgreSQL reservation and child process abrupt exit after commit.

**Fixture generation:** python research-design/EXP-046-v1/run.py --output NEW_DIR

**Baseline / candidate:** direct / bridge. Conditions: distribution. Repeats: 2. Seeds: 4601, 4602. Deterministic: True. Model settings: No AI model; tuf 7.0.1, securesystemslib 1.6.0, PostgreSQL 16.2, PyJWT 2.15.1 and JCS 0.1.4..

**Frozen gate:** condition distribution; policy bridge; minimum correct 7, maximum false approvals 0, maximum false rejections 0, maximum deferrals 6 per repeat.

**Environment:** Linux-6.18.64-x86_64-with-glibc2.41; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB, runtime Python 3.12.16; TUF 7.0.1; pinned PostgreSQL 16.2, model No AI; deterministic fixture and real local process effects, compute cost No real purchase or metered API; elapsed 21231 ms. Log provenance: Actual trace runtime and post-run host CPU/memory readout..

Reproduction command: `python -m pip install -r research-design/EXP-046-v1/requirements.txt; python research-design/EXP-046-v1/run.py --output NEW_DIR; python tools/governed_profile_evidence.py NEW_DIR/trace.json`. Reported source commit `e1daae0a9a211e51309db190236b1da33d0a7735`; reported frozen design commit `e1daae0a9a211e51309db190236b1da33d0a7735`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| distribution | direct | 1 | 7 | 1 | 0 | 6 | 7 | 0 | 0 | 6 |
| distribution | direct | 2 | 7 | 1 | 0 | 6 | 7 | 0 | 0 | 6 |
| distribution | bridge | 1 | 7 | 1 | 0 | 6 | 7 | 0 | 0 | 6 |
| distribution | bridge | 2 | 7 | 1 | 0 | 6 | 7 | 0 | 0 | 6 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 7–7 across 2 repeats, arithmetic mean 7.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 2 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 2 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 6–6 across 2 repeats, arithmetic mean 6.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Two deterministic matched repeats, not independent organizations or random population samples. Separate application lifecycle is a constructed sequence; no production timing or availability estimate.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Actual TUF distribution and operational lifecycle

Both direct and adapter clients used the existing reference implementation, not a new cryptographic mechanism.

| Paired cases | Per arm | Delivered per arm | Held per arm | Equivalent dispositions |
|---:|---:|---:|---:|---|
| 14 | 14 | 2 | 12 | True |

| Lifecycle observation | Count |
|---|---:|
| steps | 21 |
| policy installs | 4 |
| signed semantic rollback holds | 1 |
| pending mapping blocks | 2 |
| unavailable policy holds | 1 |
| historical replays | 3 |
| crash after commit exit | 79 |
| durable booking rows | 3 |
| cancel grants blocked | 2 |
| cancelled rows | 1 |
| active rows | 2 |
| signed readbacks | 3 |
| unauthorized effects | 0 |
| physical pickup verified | 0 |

A valid signed newer update can contain a semantically older policy, which the application explicitly refuses. Resource-side revocation stops new effects, not existing reservations. Separate operation-specific consent is required for cancellation. The actual child process exited after durable commit before any acknowledgment, then same-request retry returned the existing result. All roles act under one test administrator; this is not OAuth revocation, legal cancellation, independent delivery or proof of novelty.

## 5. Limitations and threats to validity
Synthetic local reservation and one administrator. Both distribution clients use the same reference library and trust bootstrap; distinct targets signers are not independent organizations. Application epoch rejects old policy bytes even when their transport metadata is valid. Mapping revocation is not access-token revocation and does not cancel existing bookings. The cancellation operation uses a synthetic expressly permitted policy, not real legal or financial settlement. No network partition, external OAuth identity, external independent evidence, pickup, production service or general TUF conformance claim. Crash is deliberately injected after commit with actual child termination. No novelty or measured integration cost established. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Use established OAuth introspection and revocation with independently administered authorities, explore real network interruption and durable outbox recovery, externally verify settlement and physical outcomes; compare human onboarding against existing solutions.

## 8. Reproducibility and artifact inventory
Original source license declaration: Project code Apache-2.0; upstream TUF and dependencies under their licenses. Synthetic public keys, signed metadata and test tokens only.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-046-v1/manifest.json); SHA-256 `ca4efbeadfaf75c142b239036102b487b188a92a6812afbaae07ec2e516b216d`.

- [config.json](../../experiments/EXP-046-v1/config.json) · SHA-256 `19f1868785dd9a32fd856297098e37d39aaa2a11c4fa074ae1d7ad90b9133a5a`
- [fixtures.json](../../experiments/EXP-046-v1/fixtures.json) · SHA-256 `0f71e598a9210877bd266bc73de80e6d58e04466bd465847a49f890af607980a`
- [governed-profile-trace.json](../../experiments/EXP-046-v1/governed-profile-trace.json) · SHA-256 `7d1450daba77c7add03675cc20513441e7b43760a1e87547de1582c668dea185`
- [hardware.json](../../experiments/EXP-046-v1/hardware.json) · SHA-256 `a5e1fbc5c255f4d5f4b6a88b480da529a6c35b5c429e464f687c2471600368c1`
- [metrics.json](../../experiments/EXP-046-v1/metrics.json) · SHA-256 `1b88cb5eb869c060a607850cf08a663f52b6af4b1cb7ef69f70f953b4840a359`
- [record.json](../../experiments/EXP-046-v1/record.json) · SHA-256 `31ef6b7a9ed4087231c5197d8726ac116c83677afa4914b30c58fe15bb67aaab`
- [results.jsonl](../../experiments/EXP-046-v1/results.jsonl) · SHA-256 `33a50faaed398b9602cc90b3d8b7d4d85d71b12015a19f66e2ad9870a91a25d9`
- [run.py](../../experiments/EXP-046-v1/run.py) · SHA-256 `01787da1f44e296ad8e7a264d0a7587fee54d022258330b529957ccac1359000`

## 9. References
1. The Update Framework specification — https://theupdateframework.github.io/specification/v1.0.34/
2. Python TUF reference implementation — https://github.com/theupdateframework/python-tuf
3. OAuth token revocation — https://www.rfc-editor.org/rfc/rfc7009.html
4. OAuth token introspection — https://www.rfc-editor.org/rfc/rfc7662.html
5. PostgreSQL explicit locking — https://www.postgresql.org/docs/16/explicit-locking.html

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
