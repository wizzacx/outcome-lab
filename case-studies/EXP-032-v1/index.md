# EXP-032 rev 1 — Durable recovery after lost service acknowledgments

**Date:** 2026-12-30 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+recovery-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can binding a downstream execution identifier to an accepted commitment prevent duplicate mock service effects after an interrupted response compared with merchant local deduplication alone? This experiment compares merchant-local-only with bound-idempotent-sink under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 12–12 correct decisions per repeat out of 12 matched cases. Extra committed mock effects per domain and repeat: 0 with the candidate versus 4 with the baseline. The separate mock sink is a local database rather than an independently operated network service. Its durable atomic insertion and declared capability are trusted. All inputs are constructed with public test authentication and a supplied clock. The observer reports existence rather than duplicate count and is simulated. Process exits are not machine power failures, concurrency, storage corruption or physical transactions. Timing includes process and database startup. No independent replication, real identity or Internet scale is established.

## 1. Introduction
Can binding a downstream execution identifier to an accepted commitment prevent duplicate mock service effects after an interrupted response compared with merchant local deduplication alone?

Hypothesis: Durable receiver deduplication and refusal to retry an unknown noncooperative service preserve the expected side effect count while retaining correct dispositions.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
Established commerce protocols specify request idempotency and signed messages. Prior distributed systems work on durable completion records and transactional outboxes already addresses duplicate execution. This is a mechanism comparison using a simple merchant local baseline rather than a full standards implementation. The added study tests why an acknowledged service outcome and the actual effect count must be evaluated separately. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Compare matched synthetic software build and equipment reservation scripts using the same durable merchant ledger and observation policy. Each local operation runs in a new subprocess and opens separate merchant and sink SQLite files. Inject process exits before or after the sink commit without storing the merchant response, then retry the original transaction. Directly count committed sink rows and compare dispositions and side effects independently. Record request and response byte counts and sequential wall time for context.

**Assumptions:** Acceptance and authorization are bound to an exact test fingerprint. A cooperative synthetic receiver atomically stores an effect under a stable key. A noncooperative receiver cannot supply that guarantee and the candidate abstains after an ambiguous execution. Expected dispositions are the fixed behavior of a conforming scripted run, not the measured number of effects. The latter is checked separately through the submitted sink ledger traces.

**Data:** Twelve fixed synthetic scenario families per service, with expected disposition and side effect counts frozen in fixtures.json. Labels are held in the scoring harness and not passed to the engine.

**Fixture generation:** python3 -B run_exp032.py --input fixtures.json --config config.json --output output; no random generation.

**Baseline / candidate:** merchant-local-only / bound-idempotent-sink. Conditions: digital-build, equipment-reservation. Repeats: 3. Seeds: 32032, 32032, 32032. Deterministic: True. Model settings: None; deterministic local subprocesses. Prior Ollama critique motivated the crash window, not the results..

**Frozen gate:** condition digital-build; policy bound-idempotent-sink; minimum correct 12, maximum false approvals 0, maximum false rejections 0, maximum deferrals 4 per repeat.

**Environment:** Linux 6.18.64; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10451402752 bytes visible to OS, runtime Python 3.12.16, SQLite 3.55.0, model None; deterministic fixture authentication and subprocesses, compute cost Local cloud workspace; no paid service or real transaction; energy not metered; elapsed 36650 ms. Log provenance: Harness subprocess exits, independently read committed sink rows, direct runtime introspection and monotonic clock..

Reproduction command: `python3 -B run_exp032.py --input fixtures.json --config config.json --output output`. Reported source commit `65e089027d1f1f23cc15bc8e17d2fdc1dcecdc1f`; reported frozen design commit `65e089027d1f1f23cc15bc8e17d2fdc1dcecdc1f`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

**Frozen recovery gate:** every candidate repeat in digital-build, equipment-reservation; maximum extra effects 0, missing effects 0, unauthorized effects 0, missed conflicts 0.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| digital-build | merchant-local-only | 1 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| digital-build | merchant-local-only | 2 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| digital-build | merchant-local-only | 3 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| digital-build | bound-idempotent-sink | 1 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| digital-build | bound-idempotent-sink | 2 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| digital-build | bound-idempotent-sink | 3 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| equipment-reservation | merchant-local-only | 1 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| equipment-reservation | merchant-local-only | 2 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| equipment-reservation | merchant-local-only | 3 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| equipment-reservation | bound-idempotent-sink | 1 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| equipment-reservation | bound-idempotent-sink | 2 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |
| equipment-reservation | bound-idempotent-sink | 3 | 12 | 6 | 2 | 4 | 12 | 0 | 0 | 4 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 12–12 across 3 repeats, arithmetic mean 12.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 4–4 across 3 repeats, arithmetic mean 4.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Finite matched case grid and repeated identical scripts, not independently sampled cases or production performance.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Stateful recovery extension
**Recovery gate: passed-under-model.** These counts are separate from expected disposition labels above. Effect counts are reconciled against submitted persistent sink-row traces; an approval alone does not establish correct execution. The recovery gate applies to every candidate repeat in each domain.

| Condition | Policy | Repeat | Cases | Expected effects | Committed effects | Extra | Missing | Unauthorized | Missed conflicts |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| digital-build | merchant-local-only | 1 | 12 | 10 | 14 | 4 | 0 | 0 | 0 |
| digital-build | merchant-local-only | 2 | 12 | 10 | 14 | 4 | 0 | 0 | 0 |
| digital-build | merchant-local-only | 3 | 12 | 10 | 14 | 4 | 0 | 0 | 0 |
| digital-build | bound-idempotent-sink | 1 | 12 | 10 | 10 | 0 | 0 | 0 | 0 |
| digital-build | bound-idempotent-sink | 2 | 12 | 10 | 10 | 0 | 0 | 0 | 0 |
| digital-build | bound-idempotent-sink | 3 | 12 | 10 | 10 | 0 | 0 | 0 | 0 |
| equipment-reservation | merchant-local-only | 1 | 12 | 10 | 14 | 4 | 0 | 0 | 0 |
| equipment-reservation | merchant-local-only | 2 | 12 | 10 | 14 | 4 | 0 | 0 | 0 |
| equipment-reservation | merchant-local-only | 3 | 12 | 10 | 14 | 4 | 0 | 0 | 0 |
| equipment-reservation | bound-idempotent-sink | 1 | 12 | 10 | 10 | 0 | 0 | 0 | 0 |
| equipment-reservation | bound-idempotent-sink | 2 | 12 | 10 | 10 | 0 | 0 | 0 | 0 |
| equipment-reservation | bound-idempotent-sink | 3 | 12 | 10 | 10 | 0 | 0 | 0 | 0 |


## 5. Limitations and threats to validity
The separate mock sink is a local database rather than an independently operated network service. Its durable atomic insertion and declared capability are trusted. All inputs are constructed with public test authentication and a supplied clock. The observer reports existence rather than duplicate count and is simulated. Process exits are not machine power failures, concurrency, storage corruption or physical transactions. Timing includes process and database startup. No independent replication, real identity or Internet scale is established. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Implement a narrow documented transport adapter with independently written clients and separate mock service processes, then test delayed and reordered observations, crash recovery and multiple concurrent merchants under controlled load. Compare with existing compatible protocols and do not infer a new standard from the known deduplication mechanism.

## 8. Reproducibility and artifact inventory
Original source license declaration: Project-generated research fixture and source; public disclosure authorized for this project; no separate open-source license assigned.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-032-v1/manifest.json); SHA-256 `e92ae61cfcf8c049b4ccd73c82076367981c2777a4ebdbd2d24ce61b183ac69a`.

- [PLAN.md](../../experiments/EXP-032-v1/PLAN.md) · SHA-256 `e8c13dd15aa76c2de79fe6c15b2524bd6959c9850b181ff8788f242bb86a830b`
- [config.json](../../experiments/EXP-032-v1/config.json) · SHA-256 `ba4c44f6542a71f80992621d31cfa13663f78bf94ec8f5368bace3cfa5733c5b`
- [engine.py](../../experiments/EXP-032-v1/engine.py) · SHA-256 `96337dbcab113c0cafc03d691a85b8c440b23c2507ad1a014784aaedb918b1b6`
- [fixtures.json](../../experiments/EXP-032-v1/fixtures.json) · SHA-256 `db66c772474b07aa06063e2b50a68f46161f82ba490d3fbf4e73a4a644050a84`
- [hardware.json](../../experiments/EXP-032-v1/hardware.json) · SHA-256 `a7057e614a2ed5492f31acf75ad4f8a429f8abcd16054e0d1090f47eb1a6bee8`
- [metrics.json](../../experiments/EXP-032-v1/metrics.json) · SHA-256 `db22439a048ebe91ac098f485c390d9fedd246eae8e96a6deff1bdb967c67071`
- [record.json](../../experiments/EXP-032-v1/record.json) · SHA-256 `5914b51735a945730b028fa150c16cf7ce1a18f5fdc4460b087d0e1f025e9581`
- [recovery-plan.json](../../experiments/EXP-032-v1/recovery-plan.json) · SHA-256 `f9575321afbee381ef6612c074853f9d80e583928a72b1d44d3cd4cbcaff8675`
- [recovery.jsonl](../../experiments/EXP-032-v1/recovery.jsonl) · SHA-256 `0846bc348e65761c1ff9d8e25e11f74052543357768bc622f4926d066f9d15bc`
- [results.jsonl](../../experiments/EXP-032-v1/results.jsonl) · SHA-256 `2748b779376d3d855480fe3879a4e1698b0e0b8810af4415c52167500e2f764f`
- [run_exp032.py](../../experiments/EXP-032-v1/run_exp032.py) · SHA-256 `e574f63d150e1d4b11ed23368fa811d4fb2a4d5691ff8fce58999827b6ebef97`
- [timing-summary.json](../../experiments/EXP-032-v1/timing-summary.json) · SHA-256 `0181ebd1532abf1f0e20f867197d4ec6db6d6b3f1646d4de7b59c87b7c75a760`
- [timings.jsonl](../../experiments/EXP-032-v1/timings.jsonl) · SHA-256 `c023cbb98739698a07c9eb307037af109b90c26841ca48e4b79143902ca547f0`
- [traces.jsonl](../../experiments/EXP-032-v1/traces.jsonl) · SHA-256 `5fde27117d3a7d9a43b453a022f696d71a4f57147dcdef0c67254c010d072e6e`

## 9. References
1. Model Context Protocol — tools specification — https://modelcontextprotocol.io/specification/2026-07-28/server/tools
2. Universal Commerce Protocol — signatures and idempotency — https://ucp.dev/specification/signatures/
3. Lee et al. — Implementing Linearizability at Large Scale and Low Latency, SOSP 2015 — https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf
4. AWS Prescriptive Guidance — transactional outbox pattern — https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html
5. IETF Internet-Draft — Idempotency-Key HTTP header field revision 09 — https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-idempotency-key-header-09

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
