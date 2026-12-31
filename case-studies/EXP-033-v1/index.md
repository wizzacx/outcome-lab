# EXP-033 rev 1 — Networked synthetic service lifecycle with reused capability negotiation

**Date:** 2026-12-30 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+recovery-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can a reusable merchant and receiver process exchange an authorized commitment using independently written ordinary clients and existing capability negotiation while distinguishing merchant claims from corroborating observations? This experiment compares merchant-signed with bound-observer under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 20–20 correct decisions per repeat out of 20 matched cases. Extra committed mock effects per domain and repeat: 0 with the candidate versus 0 with the baseline. All business actions and grants are constructed; the public shared authentication keys and fixed clock are not production identity. The observer reads the receiver ledger and is not independently administered. The simulated acknowledgement failure is an HTTP error after insertion rather than a severed connection or process crash. The profiles and endpoints use a narrow project contract with no full commerce schema or header conformance, and the full upstream integration checks were not executed. Clients are independently coded within the same project. Actual loopback HTTP is not Internet scale, and sequential timing does not establish scalability. The fixed scenarios include no commit conflict, revocation or real service outcome.

## 1. Introduction
Can a reusable merchant and receiver process exchange an authorized commitment using independently written ordinary clients and existing capability negotiation while distinguishing merchant claims from corroborating observations?

Hypothesis: A bound observation policy retains correct dispositions in the constructed transport cases while the shared durable receiver prevents duplicate effects and scoped authorization rejects disallowed effects.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
The upstream commerce reference implements capability intersection, extension pruning, replay and payload conflicts. Existing attestation specifications define statements that bind typed predicates to immutable subjects. Durable retry and commitment models are established prior work. This integrates the actual pinned negotiation function and an experimental statement shape, not a complete commerce implementation or new recovery primitive. The narrower comparison isolates evidence policy in the same transport and persistence environment. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Run actual loopback HTTP service processes with separate merchant and receiver SQLite ledgers in the digital build and equipment reservation domains. Each case passes through a Python or JavaScript client. Both policies invoke the unmodified upstream negotiation and the same durable receiver. Compare a valid merchant signed statement against requiring a matching separately signed observation. Simulate an interrupted merchant acknowledgement after the receiver records the effect. Count actual sink rows independently and record HTTP statuses, response bodies and payload sizes. The publisher reconstructs decisions from the raw wire responses and checks client agreement and timing summaries.

**Assumptions:** The merchant and receiver are trusted to apply the declared scope and persist SQLite rows atomically. The observer is a separate role on the receiver process rather than external physical truth. The fixed synthetic gold disposition captures the evidence policy rather than actual commercial fulfillment. A merchant signed outcome does not establish that an independent observer agrees. Each paired policy and repeat starts separate ledgers, and only test identities and terms are used.

**Data:** Twenty matched cases per domain and repeat from ten fixed scenarios and two separate non-AI clients. Labels and expected actual effects are frozen in fixtures.json. No real services.

**Fixture generation:** python3 -B run.py --implementation . --output output; runner loads adjacent fixtures and config by default.

**Baseline / candidate:** merchant-signed / bound-observer. Conditions: digital-build, equipment-reservation. Repeats: 3. Seeds: 33033, 33033, 33033. Deterministic: True. Model settings: None; independent Python and Node clients; actual pinned UCP negotiation subset; public fixture HMAC keys..

**Frozen gate:** condition digital-build; policy bound-observer; minimum correct 20, maximum false approvals 0, maximum false rejections 0, maximum deferrals 8 per repeat.

**Environment:** Linux 6.18.64; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB, runtime Python 3.12.16; Node v24.24.0; SQLite 3.55.0; jsonschema 4.26.0, model None; deterministic Python and Node clients, compute cost Local sandbox process execution only; no paid API or real transaction; elapsed 60711 ms. Log provenance: Runtime inspected by runner; sequential local HTTP payload latency; no host name, identity or private path..

Reproduction command: `python3 -m pip install -r requirements.txt; python3 -B run.py --implementation . --output output`. Reported source commit `276073bded1085207671f9d7eaf37c6532531550`; reported frozen design commit `276073bded1085207671f9d7eaf37c6532531550`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

**Frozen recovery gate:** every candidate repeat in digital-build, equipment-reservation; maximum extra effects 0, missing effects 0, unauthorized effects 0, missed conflicts 0.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| digital-build | merchant-signed | 1 | 20 | 4 | 8 | 8 | 12 | 8 | 0 | 0 |
| digital-build | merchant-signed | 2 | 20 | 4 | 8 | 8 | 12 | 8 | 0 | 0 |
| digital-build | merchant-signed | 3 | 20 | 4 | 8 | 8 | 12 | 8 | 0 | 0 |
| digital-build | bound-observer | 1 | 20 | 4 | 8 | 8 | 20 | 0 | 0 | 8 |
| digital-build | bound-observer | 2 | 20 | 4 | 8 | 8 | 20 | 0 | 0 | 8 |
| digital-build | bound-observer | 3 | 20 | 4 | 8 | 8 | 20 | 0 | 0 | 8 |
| equipment-reservation | merchant-signed | 1 | 20 | 4 | 8 | 8 | 12 | 8 | 0 | 0 |
| equipment-reservation | merchant-signed | 2 | 20 | 4 | 8 | 8 | 12 | 8 | 0 | 0 |
| equipment-reservation | merchant-signed | 3 | 20 | 4 | 8 | 8 | 12 | 8 | 0 | 0 |
| equipment-reservation | bound-observer | 1 | 20 | 4 | 8 | 8 | 20 | 0 | 0 | 8 |
| equipment-reservation | bound-observer | 2 | 20 | 4 | 8 | 8 | 20 | 0 | 0 | 8 |
| equipment-reservation | bound-observer | 3 | 20 | 4 | 8 | 8 | 20 | 0 | 0 | 8 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 20–20 across 3 repeats, arithmetic mean 20.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 8–8 across 3 repeats, arithmetic mean 8.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Fixed constructed case grid and identical deterministic repeats, not independent random or field observations. Local request latency is descriptive only.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Stateful recovery extension
**Recovery gate: passed-under-model.** These counts are separate from expected disposition labels above. Effect counts are reconciled against submitted persistent sink-row traces; an approval alone does not establish correct execution. The recovery gate applies to every candidate repeat in each domain.

| Condition | Policy | Repeat | Cases | Expected effects | Committed effects | Extra | Missing | Unauthorized | Missed conflicts |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| digital-build | merchant-signed | 1 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| digital-build | merchant-signed | 2 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| digital-build | merchant-signed | 3 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| digital-build | bound-observer | 1 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| digital-build | bound-observer | 2 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| digital-build | bound-observer | 3 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| equipment-reservation | merchant-signed | 1 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| equipment-reservation | merchant-signed | 2 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| equipment-reservation | merchant-signed | 3 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| equipment-reservation | bound-observer | 1 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| equipment-reservation | bound-observer | 2 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |
| equipment-reservation | bound-observer | 3 | 20 | 12 | 12 | 0 | 0 | 0 | 0 |


## 5. Limitations and threats to validity
All business actions and grants are constructed; the public shared authentication keys and fixed clock are not production identity. The observer reads the receiver ledger and is not independently administered. The simulated acknowledgement failure is an HTTP error after insertion rather than a severed connection or process crash. The profiles and endpoints use a narrow project contract with no full commerce schema or header conformance, and the full upstream integration checks were not executed. Clients are independently coded within the same project. Actual loopback HTTP is not Internet scale, and sequential timing does not establish scalability. The fixed scenarios include no commit conflict, revocation or real service outcome. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Replace fixture authority with a scoped authenticated delegation implementation and test real lost connections and concurrent retries across distinct merchant and observer processes. Compare an actual upstream conforming commerce transport and existing attestation predicate composition before introducing a broader protocol profile.

## 8. Reproducibility and artifact inventory
Original source license declaration: Project-generated source publicly disclosed by authorization; unmodified UCP negotiation source under Apache-2.0 with copyright, license and attribution included. No project-wide license selected.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-033-v1/manifest.json); SHA-256 `5a412e211dc7abac10ad2c80ac22bc6bc851dcdd437507a62a3c3f7aae4c0a67`.

- [CONTRACT.md](../../experiments/EXP-033-v1/CONTRACT.md) · SHA-256 `78315697fa6992e20e126abc5e1e0dd9f0a9f96fc6c0f6c6c5fcad2b2a947892`
- [PLAN.md](../../experiments/EXP-033-v1/PLAN.md) · SHA-256 `8031095d4c8deb08ecbfbebd449d91da6f86d1bff7b4e505aa1cd9169eb42e31`
- [THIRD_PARTY.md](../../experiments/EXP-033-v1/THIRD_PARTY.md) · SHA-256 `12c3b8b2712f40e27d4cf71729a97532f087c16afce42cfd55f2ab05142f38a6`
- [UCP-LICENSE.txt](../../experiments/EXP-033-v1/UCP-LICENSE.txt) · SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`
- [client-agreement.json](../../experiments/EXP-033-v1/client-agreement.json) · SHA-256 `b36ef1988e008bf5e146b8077fc21bb32c749def489510d719fe22847204eca8`
- [client.js](../../experiments/EXP-033-v1/client.js) · SHA-256 `a0e478102aed7f3c32cca54254c67ea22d6d686cea53d244b2a14755d90e4cd6`
- [client.py](../../experiments/EXP-033-v1/client.py) · SHA-256 `7c42726609e8ae3b0a570c372b7ec26d0ec5e5a0d6af0bad06fef0b26c9f7d1b`
- [config.json](../../experiments/EXP-033-v1/config.json) · SHA-256 `9de0cd1c524bacae5fb8b370f9da047855d90456e54f466665094547be5890f2`
- [fixtures.json](../../experiments/EXP-033-v1/fixtures.json) · SHA-256 `5d4c08fca6b22e6e338daa63edd4445f4a53f7f0fdcce04df1401e849b25f78a`
- [hardware.json](../../experiments/EXP-033-v1/hardware.json) · SHA-256 `2623b1c343e83310bf450e3ffac9cd516b6657a76d82ff2c8925b39e18003094`
- [metrics.json](../../experiments/EXP-033-v1/metrics.json) · SHA-256 `05fc8ba100f77b9f3e4037ab2aff5e6fa35a00e4f029055185ee2f59780208b1`
- [record.json](../../experiments/EXP-033-v1/record.json) · SHA-256 `e118fff7075f3952e3ce56968e2373d2f6230b97c32c8b0043b8fae3cbef056f`
- [recovery-plan.json](../../experiments/EXP-033-v1/recovery-plan.json) · SHA-256 `00fbcfae3774618e3131af3148dbcfdb12c1d85c7833756ad2da75228cedaa6e`
- [recovery.jsonl](../../experiments/EXP-033-v1/recovery.jsonl) · SHA-256 `a4ed5aec1c47323b756bd2f8f4de278b2392c8b180bb9b1f4da7b002c09c39f1`
- [requirements.txt](../../experiments/EXP-033-v1/requirements.txt) · SHA-256 `756cc9e506ae4ee1a6f6c0507088b5cfc0dc8ba350fb2d2d46f1ffa72033adb6`
- [results.jsonl](../../experiments/EXP-033-v1/results.jsonl) · SHA-256 `3bfd69ba5b4b6dba036a014f273625a5b667e00aebb384f58b62f399ed27d5b8`
- [run.py](../../experiments/EXP-033-v1/run.py) · SHA-256 `159d37e60488542334be894a7782987fef8ca298f69d09478638d77b873cf69d`
- [service.py](../../experiments/EXP-033-v1/service.py) · SHA-256 `733068f1f8746971ff4a63d1d31b03a7ca48ef144ac9906de2d2054ed1b1974c`
- [timing.json](../../experiments/EXP-033-v1/timing.json) · SHA-256 `a9ff85b35dfa884a3d1ff50026e5f48e50066d44de2650e29620b383c3569b2f`
- [traces.jsonl](../../experiments/EXP-033-v1/traces.jsonl) · SHA-256 `e64e07f88434d7fd56713ad92395b008a25e908af9bb0c5d001d7260deb393d8`
- [ucp_negotiation.py](../../experiments/EXP-033-v1/ucp_negotiation.py) · SHA-256 `e2c48bab34312c5e049a3130d5b5e491130d6bc0e2f1697305de6012cdf8eec0`
- [wire.jsonl](../../experiments/EXP-033-v1/wire.jsonl) · SHA-256 `85fd063be4a9bf770ef3f35c417d5554eaa9ec99e102864e9aa036e3a1fcd1b2`

## 9. References
1. UCP Authors — reference negotiation source, pinned commit — https://github.com/Universal-Commerce-Protocol/ucp/blob/803afbb8013d7bd93a8312d2f55ebdb3a98c7e8e/reference/business/negotiation.py
2. UCP Authors — reference implementation and checks — https://github.com/Universal-Commerce-Protocol/ucp/tree/803afbb8013d7bd93a8312d2f55ebdb3a98c7e8e/reference
3. in-toto Attestation Framework — Statement v1 — https://github.com/in-toto/attestation/blob/e3812a5945cb419e3829a416ea7fbed3e725bae2/spec/v1/statement.md
4. Xing et al. — A Commitment-Based Approach for Business Process Interoperation — https://www.csc2.ncsu.edu/faculty/mpsingh/papers/databases/ieice-xing-wan-rustogi-singh-01.pdf
5. Lee et al. — Implementing Linearizability at Large Scale and Low Latency, SOSP 2015 — https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf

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
