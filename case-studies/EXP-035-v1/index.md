# EXP-035 rev 1 — Official agent and tool SDKs with signed scoped service evidence

**Date:** 2026-12-30 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+sdk-agency-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can known public agent and tool SDKs carry a model independent service transaction while a separate receiver enforces scoped authority, recovers matching retries and exposes evidence for a distinct verifier? This experiment compares sdk-task-completion with sdk-bound-observer under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 8–8 correct decisions per repeat out of 8 matched cases. A deterministic client and provider, synthetic service requirements and one host are used; no local model was available during this run. Signatures prove possession of generated fixture keys, not real business identity or human consent. The separate observer reads the receiver ledger under the same test administration, rather than externally verified fulfillment. The failed task after execution is a deliberate injected terminal failure, not an actual severed network or process crash; the paired concurrent calls are a narrow exercise, not a load benchmark. The payload byte counters are captured by client hooks and the stored JSON is a parsed representation, not exact network bytes. No full protocol conformance harness, portable trust registry, revocation, payment, independent reproduction, adoption or general scalability is demonstrated.

## 1. Introduction
Can known public agent and tool SDKs carry a model independent service transaction while a separate receiver enforces scoped authority, recovers matching retries and exposes evidence for a distinct verifier?

Hypothesis: Existing agent and tool messaging should transport a real validation service without inventing another transport. Signed grants and durable receiver effects should bound execution, while checking signed observed fulfillment should reject incomplete or changed results and defer missing evidence even when a task completes.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
Agent messaging already defines agent cards, messages, task lifecycle and artifacts. The official agent SDK and tool SDK implement these protocols and provide maintained HTTP clients and servers. This experiment executes both pinned releases. Existing public key signatures and durable idempotent receivers are known techniques, not inventions of this project. Comparison isolates application evidence policy, not all features of either upstream standard. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Run the official agent messaging client and server over local HTTP and the official tool SDK client and server over a separate HTTP endpoint. Provider quotes an actual schema validation service. The harness issues an ephemeral public key signed grant for the exact input and quote with a real clock expiry. The receiver verifies authorization before committing an atomic SQLite row for its actual schema validation result. Retry and concurrent requests share the stable transaction identifier. A separate observer subprocess uses a newly generated private key and a read only database connection to sign persisted reports. Compare the completed task policy with the commitment and observation bound policy on the same actual exchanges. Capture both SDK HTTP response bodies as parsed records, payload counters, distinct terminal tasks and signed public artifacts. Smoke trials were unscored and discovered SDK task initialization, protobuf number and text tool result integration requirements.

**Assumptions:** The schemas, documents, expected outputs and fault modes are frozen synthetic requirements. The observer public key is pinned by the harness rather than resolved from the merchant. The receiver database is authoritative for the bounded mock effect; no private signing keys are released. Grant scope and exact terms use a restricted integral JSON canonicalization because the agent SDK protobuf data representation maps numbers to floating point; this is not a general canonical JSON standard.

**Data:** Eight frozen conditions for each service domain and repeat. Two synthetic documents each violate one declared schema minimum. Both policies share each actual SDK exchange and receiver ledger.

**Fixture generation:** python3 run.py --implementation . --output NEW_DIRECTORY

**Baseline / candidate:** sdk-task-completion / sdk-bound-observer. Conditions: invoice-validation, build-validation. Repeats: 3. Seeds: 35035, 35035, 35035. Deterministic: True. Model settings: None; deterministic ordinary SDK client and service implementation. A2A SDK 1.4.1 and MCP SDK 2.4.1, Ed25519 signing via cryptography 50.0.0, actual Draft 2020-12 jsonschema 4.26.0. Fresh signing keys, task IDs and time vary; only case dispositions and effect counts are deterministic..

**Frozen gate:** condition invoice-validation; policy sdk-bound-observer; minimum correct 8, maximum false approvals 0, maximum false rejections 0, maximum deferrals 1 per repeat.

**Environment:** Linux 6.18.64; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB, runtime Python 3.12.16; a2a-sdk 1.4.1, cryptography 50.0.0, httpx 0.28.1, jsonschema 4.26.0, mcp 2.4.1, uvicorn 0.52.1, model None; deterministic non-AI SDK client and provider, compute cost Hosted local sandbox process only; free libraries, no paid services, real payments or electricity estimate; elapsed 6127 ms. Log provenance: Runner read runtime/package versions and Linux CPU/memory; A2A and MCP HTTP hooks recorded parsed payloads and byte counters. No user identifying paths or private credentials retained..

Reproduction command: `python -m pip install -r sdk-requirements.txt; python run.py --implementation . --output NEW_DIRECTORY`. Reported source commit `68d12bfe1bd4f672322a008946c2b910026e0200`; reported frozen design commit `68d12bfe1bd4f672322a008946c2b910026e0200`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| invoice-validation | sdk-task-completion | 1 | 8 | 3 | 4 | 1 | 6 | 2 | 0 | 0 |
| invoice-validation | sdk-task-completion | 2 | 8 | 3 | 4 | 1 | 6 | 2 | 0 | 0 |
| invoice-validation | sdk-task-completion | 3 | 8 | 3 | 4 | 1 | 6 | 2 | 0 | 0 |
| invoice-validation | sdk-bound-observer | 1 | 8 | 3 | 4 | 1 | 8 | 0 | 0 | 1 |
| invoice-validation | sdk-bound-observer | 2 | 8 | 3 | 4 | 1 | 8 | 0 | 0 | 1 |
| invoice-validation | sdk-bound-observer | 3 | 8 | 3 | 4 | 1 | 8 | 0 | 0 | 1 |
| build-validation | sdk-task-completion | 1 | 8 | 3 | 4 | 1 | 6 | 2 | 0 | 0 |
| build-validation | sdk-task-completion | 2 | 8 | 3 | 4 | 1 | 6 | 2 | 0 | 0 |
| build-validation | sdk-task-completion | 3 | 8 | 3 | 4 | 1 | 6 | 2 | 0 | 0 |
| build-validation | sdk-bound-observer | 1 | 8 | 3 | 4 | 1 | 8 | 0 | 0 | 1 |
| build-validation | sdk-bound-observer | 2 | 8 | 3 | 4 | 1 | 8 | 0 | 0 | 1 |
| build-validation | sdk-bound-observer | 3 | 8 | 3 | 4 | 1 | 8 | 0 | 0 | 1 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 8–8 across 3 repeats, arithmetic mean 8.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 1–1 across 3 repeats, arithmetic mean 1.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Fixed constructed case grid, deterministic label/effect repeats; key and task identifiers may vary; measured sequential and paired concurrent latency descriptive only.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### SDK-backed actual execution and evidence
Across 48 actual transactions the separate observer recorded 30 durable receiver rows; 30 expected. 12 recorded receiver replays. Both policies share the same execution. A2A HTTP requests 109, MCP HTTP requests 180. Request / response body byte counters are captured by the SDK HTTP hooks, not reconstructed exact transport bytes. Measured per-case execution latency p50 32021.0 µs, p95 61354 µs, p99 161103 µs. These are local descriptions, not production throughput. Signed scoped grants, actual SDK result records and the separately signed database observations are recomputed by the validator. No inference of organizational independence.

## 5. Limitations and threats to validity
A deterministic client and provider, synthetic service requirements and one host are used; no local model was available during this run. Signatures prove possession of generated fixture keys, not real business identity or human consent. The separate observer reads the receiver ledger under the same test administration, rather than externally verified fulfillment. The failed task after execution is a deliberate injected terminal failure, not an actual severed network or process crash; the paired concurrent calls are a narrow exercise, not a load benchmark. The payload byte counters are captured by client hooks and the stored JSON is a parsed representation, not exact network bytes. No full protocol conformance harness, portable trust registry, revocation, payment, independent reproduction, adoption or general scalability is demonstrated. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Bind production style delegated consent and revocation to the existing signed evidence profile, implement a portable verifier and trust anchor discovery, and test process interruption and sustained concurrent load. Use actual independent agent clients and tool servers rather than adding a new orchestration protocol.

## 8. Reproducibility and artifact inventory
Original source license declaration: Original project software is Apache-2.0 to the extent held by Mayank Badole, as in repository LICENSE and COPYRIGHT.md. Third-party SDKs used as separately installed packages under upstream terms; no SDK code bundled. Research narrative and non-code materials remain reserved where applicable.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-035-v1/manifest.json); SHA-256 `5918d087dd7c099a68cfbba6d35ab66cefaae914bd50134b1519f33c695a4a24`.

- [PLAN.md](../../experiments/EXP-035-v1/PLAN.md) · SHA-256 `834193637ca750d66c435b5bc51d2c7791d14b004162b0237dd93fb1768a02e0`
- [config.json](../../experiments/EXP-035-v1/config.json) · SHA-256 `58aab626887ee736b245d8385dd7c6d6d8df17818363cddcc75f2a0591e6c665`
- [fixtures.json](../../experiments/EXP-035-v1/fixtures.json) · SHA-256 `01316796ee2a53b6335fa44867b2df813da6e08c0921b5182fd7fe76ddeb6679`
- [hardware.json](../../experiments/EXP-035-v1/hardware.json) · SHA-256 `c282572c1a14e69213d838bea576c944c8793cd99026a428b554f5ceda94ac36`
- [metrics.json](../../experiments/EXP-035-v1/metrics.json) · SHA-256 `31d050ab6e1cf1dd953ff4e4a19a161d680e4c3a72892668e9c9d9b544a3f664`
- [record.json](../../experiments/EXP-035-v1/record.json) · SHA-256 `05293678ab9590512c79830746d64e25a9db94470a143a998d482a30c6832423`
- [results.jsonl](../../experiments/EXP-035-v1/results.jsonl) · SHA-256 `7a97dea6b6782930bb0e7f457827916c21f4ed4e00804e9da3443643cd917436`
- [run.py](../../experiments/EXP-035-v1/run.py) · SHA-256 `0df68d1bd47bf9afd616f892200fabde711484d353bb74298a90bc28f84a06c5`
- [sdk-requirements.txt](../../experiments/EXP-035-v1/sdk-requirements.txt) · SHA-256 `752ce9f987c3d48d9704ca955154b05aa3b16ff2c1389fcf436141e42ea4259d`
- [sdk-trace.json](../../experiments/EXP-035-v1/sdk-trace.json) · SHA-256 `2c2af2f4f994416fefeb18e3c00147f4982a74fa028f3cd9bb046b6f631da002`
- [sdk_agency.py](../../experiments/EXP-035-v1/sdk_agency.py) · SHA-256 `afb825c9ed145e9eaff02f2d6e4494b01897ddb67c1073aa7eba9ba2603a5460`

## 9. References
1. Official A2A SDK v1.4.1 pinned README — https://github.com/a2aproject/a2a-python/blob/30c76b0d25a1f49bdc548466ebcc42ab9f740c11/README.md
2. A2A SDK JSON-RPC route implementation — https://github.com/a2aproject/a2a-python/blob/30c76b0d25a1f49bdc548466ebcc42ab9f740c11/src/a2a/server/routes/jsonrpc_routes.py
3. Official MCP SDK v2.4.1 pinned README — https://github.com/modelcontextprotocol/python-sdk/blob/8472c8a24364fe3015cae5948de5f58904edd708/README.md
4. MCP SDK v2 changes and protocol transition — https://github.com/modelcontextprotocol/python-sdk/blob/8472c8a24364fe3015cae5948de5f58904edd708/docs/whats-new.md
5. RFC 8032 Edwards-Curve Digital Signature Algorithm — https://www.rfc-editor.org/rfc/rfc8032.html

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
