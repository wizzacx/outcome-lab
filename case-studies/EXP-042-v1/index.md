# EXP-042 rev 1 — Integrated digital lifecycle using existing standards and a portable envelope

**Date:** 2026-12-31 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+portable-lifecycle-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Does a common envelope add a correctness advantage over a competent direct composition of established transaction and evidence controls? This experiment compares direct with envelope under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 12–12 correct decisions per repeat out of 12 matched cases. One host and one test administrator with distinct role keys and processes. Both profiles share the same implemented service and verifier; the separate Node client smoke is unscored. Only bounded digital service predicates, not physical reservation, pickup, paid transaction, actual OAuth deployment, full SDK conformance or independent business trust. No distributional or latency advantage inferred. Request bytes are body sizes only, not transport overhead or integration effort. Identical study-controlled answers and fixtures do not imply arbitrary policy semantics are solved. No public preregistration; the local source snapshot was hashed before execution.

## 1. Introduction
Does a common envelope add a correctness advantage over a competent direct composition of established transaction and evidence controls?

Hypothesis: Both direct composition and portable packaging should enforce equivalent safe commitment and contract-derived fulfillment checks. A common wrapper alone should not be presumed foundational.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
Rich Authorization Requests provide structured permission context. JSON Canonicalization Scheme defines deterministic bytes. JWT best practices define explicit token types and scoped validation. Agent-to-Agent and MCP convey tasks and tools; in toto supports signed links and verified artifact policies. The baseline is a direct composition with the same safeguards, not task completion or an inferior security control. The candidate changes packaging rather than cryptography. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Run actual loopback merchant and receiver SDK processes under separately generated keys. Match two digital service predicates and fault cases across both packaging styles. Check canonical authority against the outer contract, persist the exact merchant choice before return, independently verify proof at the receiver, run the actual provider role and record signed delivery bytes. A separate witness obtains buyer input and delivered bytes across separate HTTP sources; full signed layout verification independently checks the predicate against the agreed contract. Reconcile recorded SDK request and response data, signature bindings, effect rows and witness observations. Record pre-scoring local source hashes; commit exact source after execution.

**Assumptions:** Test authority and merchant keys are separately generated and pinned to resource and buyer. The receiver role is trusted to run only the local supported predicates; the witness has separate signing material and retrieves evidence without querying the receiver database. All roles share a host administrator.

**Data:** Two bounded digital predicates, twelve fault/control modes, two packaging styles, three seeded inputs each. Actual local A2A and MCP processes, signed exact commitment and external witness bytes.

**Fixture generation:** python research-design/EXP-042-v1/run.py --output NEW_DIR

**Baseline / candidate:** direct / envelope. Conditions: eligible-records, bounded-allocation. Repeats: 3. Seeds: 4200, 4201, 4202. Deterministic: True. Model settings: No AI model; actual A2A SDK 1.4.1, MCP 2.4.1, rfc8785 0.1.4, PyJWT 2.15.1, in-toto 3.1.0..

**Frozen gate:** condition eligible-records; policy envelope; minimum correct 12, maximum false approvals 0, maximum false rejections 0, maximum deferrals 1 per repeat.

**Environment:** Linux-6.18.64-x86_64-with-glibc2.41; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB (host readout after run), runtime Python 3.12.16; PyJWT 2.15.1, a2a-sdk 1.4.1, cryptography 50.0.0, in-toto 3.1.0, mcp 2.4.1, rfc8785 0.1.4, model Not applicable, deterministic local test clients, compute cost No real payment or metered API; elapsed 90662 ms. Log provenance: Actual elapsed time and package versions in runtime trace; CPU/memory read from same cloud host after run..

Reproduction command: `python -m pip install -r research-design/EXP-042-v1/requirements.txt; python research-design/EXP-042-v1/run.py --output NEW_DIR; python research-design/EXP-042-v1/audit.py NEW_DIR/trace.json`. Reported source commit `6b5dcb5df248baf7999daf242129150a03571446`; reported frozen design commit `6b5dcb5df248baf7999daf242129150a03571446`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| eligible-records | direct | 1 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| eligible-records | direct | 2 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| eligible-records | direct | 3 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| eligible-records | envelope | 1 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| eligible-records | envelope | 2 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| eligible-records | envelope | 3 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| bounded-allocation | direct | 1 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| bounded-allocation | direct | 2 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| bounded-allocation | direct | 3 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| bounded-allocation | envelope | 1 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| bounded-allocation | envelope | 2 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |
| bounded-allocation | envelope | 3 | 12 | 3 | 8 | 1 | 12 | 0 | 0 | 1 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 12–12 across 3 repeats, arithmetic mean 12.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 1–1 across 3 repeats, arithmetic mean 1.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Constructed matched grid; descriptive wire byte counts only, no inference to a population or deployment. Local pre-scoring source hash preserved, source commit created after full execution.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Integrated standards composition versus portable packaging

| Profile | Cases | Commitments | Effects | Unauthorized effects | A2A messages | Request body bytes | MCP calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| direct | 72 | 48 | 36 | 0 | 96 | 243279 | 78 |
| envelope | 72 | 48 | 36 | 0 | 96 | 247023 | 78 |

Both compositions use the same strong standards-backed controls and independent witness-fetch path. Equivalent dispositions do not establish a new protocol; packaging has no tested correctness advantage. Wire counts describe actual captured A2A message bodies, not end-to-end network overhead or engineering effort. Two digital predicates on one host, not separate firms or physical fulfillment.

## 5. Limitations and threats to validity
One host and one test administrator with distinct role keys and processes. Both profiles share the same implemented service and verifier; the separate Node client smoke is unscored. Only bounded digital service predicates, not physical reservation, pickup, paid transaction, actual OAuth deployment, full SDK conformance or independent business trust. No distributional or latency advantage inferred. Request bytes are body sizes only, not transport overhead or integration effort. Identical study-controlled answers and fixtures do not imply arbitrary policy semantics are solved. No public preregistration; the local source snapshot was hashed before execution. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Test separate independently administered business implementations, actual time bound reservation with distinct evidence of uptake, revocation and real interruption, portable business document mapping and independently verified transparency service receipts. Compare integration effort and independent interpretations against existing compositions.

## 8. Reproducibility and artifact inventory
Original source license declaration: Original project code Apache-2.0; dependencies under upstream licenses. Sanitized synthetic public keys and short-lived synthetic tokens, no private keys.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-042-v1/manifest.json); SHA-256 `7540b43f2bc11df52467e96e6500143226fe70a39f66dc21690ea05f556f20af`.

- [PLAN.md](../../experiments/EXP-042-v1/PLAN.md) · SHA-256 `8c63cebcb97162a9456f4c8e9e7e77ff0db618baf427860951f97323a28d0fb5`
- [audit.py](../../experiments/EXP-042-v1/audit.py) · SHA-256 `4cf50fd9d5f37ce426b652fdc19ff73321b441f7a12e8207c9f772e66aa93f57`
- [config.json](../../experiments/EXP-042-v1/config.json) · SHA-256 `c3e81e79bfaf24f736af82fa964612b46e32ad6a4f531f0a5a4461411e8a962e`
- [design-sha256.txt](../../experiments/EXP-042-v1/design-sha256.txt) · SHA-256 `d22bb068089ca2e6a3e6cbcfd2200f5c5a73c4f68f93723f916e8751459d2331`
- [fixtures.json](../../experiments/EXP-042-v1/fixtures.json) · SHA-256 `4b478fb55c4695edf717c90d0d4c67e38da7e58a4f9c2a69c20100c97a7fcd82`
- [hardware.json](../../experiments/EXP-042-v1/hardware.json) · SHA-256 `f176112795096601d6ed3091b8a607b6896007000d9d7177369d3431b2e9fc18`
- [metrics.json](../../experiments/EXP-042-v1/metrics.json) · SHA-256 `86dd2f5153976b731b2f2bf7771ea22efe076d21606be1be5065616c73b1110e`
- [portable-lifecycle-trace.json](../../experiments/EXP-042-v1/portable-lifecycle-trace.json) · SHA-256 `22beec486d6ba77ef7c3980e7c918591d6ea7d767699e6e36b13ec6ead906ef2`
- [portable_lifecycle.py](../../experiments/EXP-042-v1/portable_lifecycle.py) · SHA-256 `9760c87c8099563edbfc99b4ff36eddf39279a2fbf63b78ce2e1931717049803`
- [record.json](../../experiments/EXP-042-v1/record.json) · SHA-256 `b7ab7a104b3bb0e514c663e9e7caac8eaa2cefb751ac499a314262aa79e1e068`
- [requirements.txt](../../experiments/EXP-042-v1/requirements.txt) · SHA-256 `71228a0c4d1ea7be21b73bf8c24cdecba918b3bfa4602078b7ec47cba16bd4e9`
- [results.jsonl](../../experiments/EXP-042-v1/results.jsonl) · SHA-256 `e4c7dbded416dd8fb50e318eada615fb58ebfbad920cd3154c2cbe0e4d69f28a`
- [run.py](../../experiments/EXP-042-v1/run.py) · SHA-256 `c2eccfc0260a8a52a77800f0e9405203cfb8ecaa547ca5f8e5a8a8663cff3a70`

## 9. References
1. OAuth Rich Authorization Requests — https://www.rfc-editor.org/rfc/rfc9396.html
2. JSON Canonicalization Scheme — https://www.rfc-editor.org/rfc/rfc8785.html
3. JWT Best Current Practices — https://www.rfc-editor.org/rfc/rfc8725.html
4. A2A Python SDK — https://github.com/a2aproject/a2a-python
5. MCP Python SDK — https://github.com/modelcontextprotocol/python-sdk
6. in-toto specification — https://in-toto.io/docs/specs/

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
