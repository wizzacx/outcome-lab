# EXP-039 rev 1 — Contract derived digital fulfillment with the existing in toto verifier

**Date:** 2026-12-31 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+contract-in-toto-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can a competent established signed evidence verifier validate bounded service fulfillment from the agreed contract rather than a prewritten answer? This experiment compares manual-in-toto-policy with contract-compiled-in-toto under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 8–8 correct decisions per repeat out of 8 matched cases. Only bounded digital predicates on synthetic inputs are tested. Multiple acceptable results exist but properties must be specified in the agreed contract; no general semantic or physical truth is inferred. The witness and provider have distinct processes and signing keys and the witness retrieves artifacts outside the provider, but all run on one host under one administration. The witness can deliberately lie; an independently executed local predicate catches the tested lie because the customer has access to the required digital artifacts. Neither independent organizations, remote physical evidence, key revocation, legal enforcement, actual merchant settlement, general transport conformance nor scale is established. Both policies intentionally use the same upstream verification engine and inspection, so this is not independent implementation verification. The previous merchant commitment bypass and race experiment is not closed by this study.

## 1. Introduction
Can a competent established signed evidence verifier validate bounded service fulfillment from the agreed contract rather than a prewritten answer?

Hypothesis: The existing signed layout and inspection engine should suffice for supported digital predicates with separately obtained evidence. A restricted contract compiler should produce equivalent policies without inventing another verification mechanism.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
The in toto specification and maintained implementation already authenticate roles, artifact chains and signed owner policies, and run client side inspections. The library warns but does not decisively enforce declared functionary commands, so the test uses explicit trusted inspection and artifact rules. The manual baseline exercises the full existing implementation; the candidate uses the same implementation with an automatically derived restricted layout. Equal success supports reuse, not superiority or novelty. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Freeze typed customer contracts and case conditions before execution. Actual in toto signed layout and link envelopes use distinct generated EdDSA role keys. The provider records an actual digital artifact. A separate witness process fetches customer source and delivered product from two loopback HTTP origins and evaluates the agreed relation independently of the inspection implementation. A verifier fetches the current bytes and runs the complete upstream verification engine against both a manually authored policy and a generated policy. The signed layout requires designated role links, artifact matches and a local trusted inspection of the agreed contract. Both policies share the execution and evidence. Test alternate valid outputs, authentic but incorrect results, a deliberately lying witness, changed delivered bytes, changed contract, absent witness and the wrong witness signer. No receiver database is queried.

**Assumptions:** Buyer locally pins the accepted contract, owner and role keys and expiry. The contract compiler selects only a known predicate and trusted local inspection; untrusted artifacts do not provide executable verification logic. Input bytes are customer controlled, the witness obtains a delivered copy over a separate local origin, and the verifier checks current bytes. Actual result is evaluated against relational obligations and not compared to a preassigned output. Private keys are synthetic and not released. Missing witness evidence defers rather than silently approving.

**Data:** Two typed contracts with multiple valid results; seeded customer inputs and eight paired evidence and service scenarios. No precomputed expected report used by either verifier.

**Fixture generation:** python run.py --implementation infrastructure --output NEW_DIR

**Baseline / candidate:** manual-in-toto-policy / contract-compiled-in-toto. Conditions: eligible-records, bounded-allocation. Repeats: 3. Seeds: 39001, 39002, 39003. Deterministic: True. Model settings: None. Actual in-toto 3.1.0 DSSE envelopes, securesystemslib 1.6.0 Ed25519; separate provider and witness processes, HTTP buyer-owned sources and delivery copy..

**Frozen gate:** condition eligible-records; policy contract-compiled-in-toto; minimum correct 8, maximum false approvals 0, maximum false rejections 0, maximum deferrals 1 per repeat.

**Environment:** Linux 6.18.64; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB, runtime Python 3.12.16; cryptography 50.0.0, in-toto 3.1.0, securesystemslib 1.6.0, model None; ordinary deterministic digital service and witness, compute cost Local hosted sandbox and free installed libraries; no real payment or paid APIs; elapsed 56868 ms. Log provenance: Actual in-toto DSSE envelopes, distinct generated role keys, HTTP request paths, stored observed artifacts, upstream verifier exit reasons and runtime captured. No private signing key or identifying paths..

Reproduction command: `python -m pip install -r contract-requirements.txt; python run.py --implementation . --output NEW_DIR`. Reported source commit `8ded916f4807d9b0849271d4fcfdfc5ec0c4eb31`; reported frozen design commit `8ded916f4807d9b0849271d4fcfdfc5ec0c4eb31`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| eligible-records | manual-in-toto-policy | 1 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| eligible-records | manual-in-toto-policy | 2 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| eligible-records | manual-in-toto-policy | 3 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| eligible-records | contract-compiled-in-toto | 1 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| eligible-records | contract-compiled-in-toto | 2 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| eligible-records | contract-compiled-in-toto | 3 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| bounded-allocation | manual-in-toto-policy | 1 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| bounded-allocation | manual-in-toto-policy | 2 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| bounded-allocation | manual-in-toto-policy | 3 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| bounded-allocation | contract-compiled-in-toto | 1 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| bounded-allocation | contract-compiled-in-toto | 2 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |
| bounded-allocation | contract-compiled-in-toto | 3 | 8 | 2 | 5 | 1 | 8 | 0 | 0 | 1 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 8–8 across 3 repeats, arithmetic mean 8.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 1–1 across 3 repeats, arithmetic mean 1.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Matched constructed cases, descriptive decisions only; fresh keys and timings differ. Same verifier engine intentionally used to determine whether existing implementation solves this scope.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Existing standard versus contract adapter
Full manually authored in-toto and compiled contract policy agreed on 48/48 shared signed evidence cases; 126 separate witness HTTP artifact fetches. Adoption decision: **adopt-existing-in-toto**. Both policies perform upstream signed-layout and link verification and a real local inspection. Neither receives a prewritten report. The verifier separately audits stored DSSE signatures, input and delivered artifact bindings, and the contract predicate. The same engine is deliberately reused; equality is not proof of independent implementations or of organizational independence.

## 5. Limitations and threats to validity
Only bounded digital predicates on synthetic inputs are tested. Multiple acceptable results exist but properties must be specified in the agreed contract; no general semantic or physical truth is inferred. The witness and provider have distinct processes and signing keys and the witness retrieves artifacts outside the provider, but all run on one host under one administration. The witness can deliberately lie; an independently executed local predicate catches the tested lie because the customer has access to the required digital artifacts. Neither independent organizations, remote physical evidence, key revocation, legal enforcement, actual merchant settlement, general transport conformance nor scale is established. Both policies intentionally use the same upstream verification engine and inspection, so this is not independent implementation verification. The previous merchant commitment bypass and race experiment is not closed by this study. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Retain the established in toto verifier and add a versioned contract evidence profile. Test the service side authorization boundary separately, then operate a witness and buyer verifier with independent trust administration and distinct merchant services. For noncomputable promises, evaluate attestation sources and explicit unknown outcomes rather than manufacturing truth.

## 8. Reproducibility and artifact inventory
Original source license declaration: Original project software Apache-2.0 to the extent held by Mayank Badole; in-toto Apache-2.0 and separate dependencies under their upstream terms; no upstream source or keys bundled. Research narrative and non-code evidence remain reserved where applicable.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-039-v1/manifest.json); SHA-256 `570aaae8e6d5694cce0e3dd6734a5cc2db3c51c9a92107d49271b756e416347f`.

- [PLAN.md](../../experiments/EXP-039-v1/PLAN.md) · SHA-256 `864461ea3f1e7d6bbacd444c773be723cd4f682ceab6719b13f728ee023c6dfd`
- [config.json](../../experiments/EXP-039-v1/config.json) · SHA-256 `64e60390942205ab02d55de73df8516f108a5477a177522723d3d7c11da0ed47`
- [contract-requirements.txt](../../experiments/EXP-039-v1/contract-requirements.txt) · SHA-256 `6b467b05b7cdc6c1819c207fc5f4db25c25f05fef9adc62c5f79d52f1d832ef3`
- [contract-trace.json](../../experiments/EXP-039-v1/contract-trace.json) · SHA-256 `313d00f4535189a9c9fdff3efbd1a499f4a88e40f5c048220248ad20aa8c3fa5`
- [contract_verifier.py](../../experiments/EXP-039-v1/contract_verifier.py) · SHA-256 `91442bdb0bc0e13779db658918fc05a427392d8faac283a24121eb345e502e68`
- [fixtures.json](../../experiments/EXP-039-v1/fixtures.json) · SHA-256 `5b966e64f41567b034ab2b639e07d30cb47e2fb534451ebaf910e433707cfe5b`
- [hardware.json](../../experiments/EXP-039-v1/hardware.json) · SHA-256 `22858185a94eb8d2e35a6552041e5489f5fe0874c8a8629bcb936aa9298dd0dd`
- [inspection.py](../../experiments/EXP-039-v1/inspection.py) · SHA-256 `ea848e04e8f46dfb847ca85636125a7e4a749c5e8e5d6dd7acfce9e507224728`
- [metrics.json](../../experiments/EXP-039-v1/metrics.json) · SHA-256 `75c7a189cbb04e3866e21918fa3660a8fec260911c4b9ad2e0b1c060afe7af44`
- [record.json](../../experiments/EXP-039-v1/record.json) · SHA-256 `99ed1d7255393b861b71f40545be8c92ac67a5dde2bdd96d12a39019a5dd3719`
- [results.jsonl](../../experiments/EXP-039-v1/results.jsonl) · SHA-256 `8fd7935751e0e82ac6c379bafad3ff2c110d656d359cbd0bc0a49f2e9b810ae2`
- [role.py](../../experiments/EXP-039-v1/role.py) · SHA-256 `a4f6edce0779d3ab7c36b845b3068d819846d0c337c907fdac62ad37861492e8`
- [run.py](../../experiments/EXP-039-v1/run.py) · SHA-256 `b052fd331a80f94e251258728a02d01a92d7d2a94ef7f5875bf9141f311986e1`
- [sign_role.py](../../experiments/EXP-039-v1/sign_role.py) · SHA-256 `a1d449bcdee4811a94b169b84d928c54d8f5b1829553c50f5456ccba1c760da7`

## 9. References
1. in-toto specification — https://github.com/in-toto/specification/blob/master/in-toto-spec.md
2. in-toto 3.1.0 verifier exact source — https://github.com/in-toto/in-toto/blob/c82fe5d21aaa61c7f1a213db20a46f10bb3f411a/in_toto/verifylib.py
3. in-toto verification documentation — https://in-toto.readthedocs.io/en/stable/command-line-tools/in-toto-verify.html
4. in-toto layout creation example — https://in-toto.readthedocs.io/en/stable/layout-creation-example.html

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
