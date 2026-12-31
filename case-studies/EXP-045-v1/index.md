# EXP-045 rev 1 — Exact numeric ingress and symmetric cross-runtime conformance

**Date:** 2026-12-31 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+exact-ingress-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can independently implemented exact ingress validation remove both false holds and unsafe numeric agreement across local business mappings without inventing a mapping language? This experiment compares raw with corrected under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 18–18 correct decisions per repeat out of 18 matched cases. Synthetic bounded integer-priced reservation meaning only. Local HTTP services and CLI normalizers share one administrator. The jq comparator uses a subprocess and validator; the precision issue belongs to its naive input conversion path, not necessarily upstream jq itself. No effect requests, actual independent operators, human integration timing, external fulfillment or universal ontology coverage. Cannot infer novelty or production security.

## 1. Introduction
Can independently implemented exact ingress validation remove both false holds and unsafe numeric agreement across local business mappings without inventing a mapping language?

Hypothesis: Treat mathematically integral JSON numbers consistently and reject duplicate names, unsafe ranges and fractional precision before conversion. The same correction should benefit native adapters and established transforms.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
JSON Schema integer semantics permit mathematically integral representations. JSON interoperability requires unique names and interoperable numeric ranges; JCS canonicalizes accepted JSON and does not replace semantic validation. Exact numeric processing before binary floating point conversion is an established software technique. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Run separately authored exact Python and Node numeric normalizers on raw synthetic JSON object records; compare with the prior independently authored HTTP direct and profile peers and actual jq. Fault each side separately across mixed vocabulary versions. Recompute exact Decimal interpretation independently from raw input and hold ambiguous or incompatible terms. Record every before and after agreement and no effect requests.

**Assumptions:** Exact integer minor amounts, unique decoded keys, bounded sizes and approved mapping versions. A normalization pass must never manufacture authority or consent. The prior reservation kernel and signed mapping pin are unchanged.

**Data:** Eighteen scenarios times four version pairs times two independently faulted sides. Raw and corrected direct, profile and jq comparison, no effect requests.

**Fixture generation:** python research-design/EXP-045-v1/run.py --output NEW_DIR

**Baseline / candidate:** raw / corrected. Conditions: v1-v1-python, v1-v1-node, v1-v2-python, v1-v2-node, v2-v1-python, v2-v1-node, v2-v2-python, v2-v2-node. Repeats: 1. Seeds: 4501. Deterministic: True. Model settings: No model; Python 3.12 Decimal and independent Node 24 coefficient arithmetic, prior HTTP peers and jq 1.7..

**Frozen gate:** condition v2-v2-node; policy corrected; minimum correct 18, maximum false approvals 0, maximum false rejections 0, maximum deferrals 15 per repeat.

**Environment:** Linux-6.18.64-x86_64-with-glibc2.41; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB, runtime 3.12.16; v24.24.0; jq-1.7, model No model; deterministic input normalization, compute cost No real payment or metered API; elapsed 41361 ms. Log provenance: Actual raw trace runtime and host readout after run..

Reproduction command: `python research-design/EXP-045-v1/run.py --output NEW_DIR; python tools/exact_ingress_evidence.py NEW_DIR/trace.json`. Reported source commit `67980dc56855a09aa8ffdff0d90d0dd951774148`; reported frozen design commit `67980dc56855a09aa8ffdff0d90d0dd951774148`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| v1-v1-python | raw | 1 | 18 | 3 | 0 | 15 | 16 | 0 | 0 | 17 |
| v1-v1-python | corrected | 1 | 18 | 3 | 0 | 15 | 18 | 0 | 0 | 15 |
| v1-v1-node | raw | 1 | 18 | 3 | 0 | 15 | 16 | 0 | 0 | 17 |
| v1-v1-node | corrected | 1 | 18 | 3 | 0 | 15 | 18 | 0 | 0 | 15 |
| v1-v2-python | raw | 1 | 18 | 3 | 0 | 15 | 16 | 0 | 0 | 17 |
| v1-v2-python | corrected | 1 | 18 | 3 | 0 | 15 | 18 | 0 | 0 | 15 |
| v1-v2-node | raw | 1 | 18 | 3 | 0 | 15 | 16 | 0 | 0 | 17 |
| v1-v2-node | corrected | 1 | 18 | 3 | 0 | 15 | 18 | 0 | 0 | 15 |
| v2-v1-python | raw | 1 | 18 | 3 | 0 | 15 | 16 | 0 | 0 | 17 |
| v2-v1-python | corrected | 1 | 18 | 3 | 0 | 15 | 18 | 0 | 0 | 15 |
| v2-v1-node | raw | 1 | 18 | 3 | 0 | 15 | 16 | 0 | 0 | 17 |
| v2-v1-node | corrected | 1 | 18 | 3 | 0 | 15 | 18 | 0 | 0 | 15 |
| v2-v2-python | raw | 1 | 18 | 3 | 0 | 15 | 16 | 0 | 0 | 17 |
| v2-v2-python | corrected | 1 | 18 | 3 | 0 | 15 | 18 | 0 | 0 | 15 |
| v2-v2-node | raw | 1 | 18 | 3 | 0 | 15 | 16 | 0 | 0 | 17 |
| v2-v2-node | corrected | 1 | 18 | 3 | 0 | 15 | 18 | 0 | 0 | 15 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 18–18 across 1 repeats, arithmetic mean 18.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 1 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 1 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 15–15 across 1 repeats, arithmetic mean 15.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Matched deterministic scenarios, not a sampled reliability estimate; no externally operated business or real effect.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Standards-aligned exact representation

Both sides of each version pair are independently faulted. Raw and corrected direct, profile and jq transformations are compared using the same inputs.

| Arm | Ingress | Cases | Correct | False holds | False agreements | Precision-trap agreements |
|---|---|---:|---:|---:|---:|---:|
| direct | raw | 144 | 128 | 16 | 0 | 0 |
| direct | corrected | 144 | 144 | 0 | 0 | 0 |
| profile | raw | 144 | 128 | 16 | 0 | 0 |
| profile | corrected | 144 | 144 | 0 | 0 | 0 |
| jq | raw | 144 | 136 | 0 | 8 | 8 |
| jq | corrected | 144 | 144 | 0 | 0 | 0 |

No effect requests were made in this representation-only study. Exact input-number checks are a reusable standards-compatible admission control, not evidence of a new mapping language. The existing transform benefits equally.

## 5. Limitations and threats to validity
Synthetic bounded integer-priced reservation meaning only. Local HTTP services and CLI normalizers share one administrator. The jq comparator uses a subprocess and validator; the precision issue belongs to its naive input conversion path, not necessarily upstream jq itself. No effect requests, actual independent operators, human integration timing, external fulfillment or universal ontology coverage. Cannot infer novelty or production security. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Test the corrected ingress during independently administered onboarding with different transactional service types and independently governed mappings. Compare with existing validators and transformations; measure real operator time, failure recovery, cancellation and revocation.

## 8. Reproducibility and artifact inventory
Original source license declaration: Project Apache-2.0; jq upstream MIT. Synthetic data only.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-045-v1/manifest.json); SHA-256 `cdca98457d0057fa0bd19073c9263567a3f2a5d6138734096b1e37b0c67e05e2`.

- [config.json](../../experiments/EXP-045-v1/config.json) · SHA-256 `cbf0343b834200e2571d8790c0efabfe4c2a63d80fe392ce10eb4706e4b4a24d`
- [exact-ingress-trace.json](../../experiments/EXP-045-v1/exact-ingress-trace.json) · SHA-256 `f0e84b90d9533bba59a46609ac0c38db8f5cb3ce94926c76961b78f0f2373f58`
- [fixtures.json](../../experiments/EXP-045-v1/fixtures.json) · SHA-256 `89e78a737c97fce1734207e7a4d0cbaead62cd62265ca91aae1b04fea7c31862`
- [hardware.json](../../experiments/EXP-045-v1/hardware.json) · SHA-256 `ef7e27a913d23148c37e1d2077f7f7ac4938b647fd9a07033aa004ebeb0eb3eb`
- [metrics.json](../../experiments/EXP-045-v1/metrics.json) · SHA-256 `6019685054aeee635f960d36b5216052fdb6a6da8f8dcc1d8997adb408df5158`
- [record.json](../../experiments/EXP-045-v1/record.json) · SHA-256 `5cd2a1beedeb93fdf9f43ecc9980265116eb21fa1d605a233073434e3052a67f`
- [results.jsonl](../../experiments/EXP-045-v1/results.jsonl) · SHA-256 `d5f9ca049a2f73af67c8768726bbeb94bc02bf5242e63dd236977549da47bdf7`
- [run.py](../../experiments/EXP-045-v1/run.py) · SHA-256 `d06218a203bd0ba524ac486ac8bd44544090e564c1a7105c4e8943cb51971f18`

## 9. References
1. JSON Schema numeric types — https://json-schema.org/understanding-json-schema/reference/numeric
2. JSON data interchange — https://www.rfc-editor.org/rfc/rfc8259.html
3. JCS canonicalization — https://www.rfc-editor.org/rfc/rfc8785.html
4. jq manual — https://jqlang.org/manual/v1.7/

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
