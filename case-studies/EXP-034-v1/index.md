# EXP-034 rev 1 — Model backed agencies transact a bounded data service

**Date:** 2026-12-30 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+agency-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can a pair of model backed agencies use an existing agent messaging structure to exchange a real service artifact while preserving bounded authorization and distinguishing completed tasks from fulfilled commitments? This experiment compares task-completion with bound-artifact under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 3–3 correct decisions per repeat out of 3 matched cases. The initial pilot is exploratory and does not exercise the intended corrupt artifact. The follow-up uses constructed inputs, a fixed provider and fixed price, same model and local thread based HTTP server, no independently operated agencies, no persistent ledger or cryptographic identity, no actual payment, and no production service discovery or full protocol conformance. The artifact check uses a complete deterministic oracle for a simple task; more complex services may not have such an oracle. No broad novelty, independent reproduction, scalability or general model reliability is established.

## 1. Introduction
Can a pair of model backed agencies use an existing agent messaging structure to exchange a real service artifact while preserving bounded authorization and distinguishing completed tasks from fulfilled commitments?

Hypothesis: A local buying agency and service agency can exchange a synthetic scoped offer and execute a real normalization tool. A deterministic check of the accepted terms and output should reject incomplete artifacts even if the task is marked completed.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
The published Agent to Agent protocol already supports a discoverable agent card, capability information, messages, tasks and artifacts. Its official Python library has compatibility support for the messaging version used here. The prototype manually implements a narrow synchronous subset and retains agent messaging rather than creating a new transport. Structured model outputs provide an action proposal; they do not establish authorization or outcome truth. This is an application-level comparison, not a benchmark against the official SDK or evidence that the existing protocol cannot carry verified artifacts. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
The buying agency discovers a provider card over local HTTP then requests a scoped quote over the versioned agent messaging pattern. The provider model chooses to offer or decline a fixed price service. The buyer model chooses accept or decline against a synthetic budget. Deterministic scope checks gate execution. The provider runs a real list cleaning function and returns a structured task artifact. Compare task completion alone with exact terms, artifact hash and independently recomputed expected output checks on the same exchanges. The initial pilot leaked the fault label through the transaction identifier; its corrupted case was declined before execution. Preserve the pilot trace and freeze the follow-up that removes transaction identifiers from the model prompt before execution. Check actual execution coverage separately so an untested fault cannot be interpreted as success.

**Assumptions:** All inputs and prices are synthetic, no currency or settlement is involved, and a simple deterministic oracle can independently recompute the exact requested transformation. The buyer and provider run separate role prompts in the same local model and process environment. The provider website address is known to the local harness, not discovered across the public Internet. The service type and terms are narrowly hard coded.

**Data:** Three fixed cases per seed: valid normalization, deliberately incomplete output with a valid self-hash, and a quote beyond the customer's budget. Six synthetic strings with duplicates, casing, whitespace and an empty entry; actual oracle is three normalized entries. The task and artifact policies share the same exchanges.

**Fixture generation:** python3 run.py > agency-trace.json; the frozen runner embeds case fixtures and the model options. The pilot is preserved separately; the follow-up removes the fault clue from the buyer prompt.

**Baseline / candidate:** task-completion / bound-artifact. Conditions: data-normalization. Repeats: 3. Seeds: 20261230, 20261231, 20270101. Deterministic: False. Model settings: Local Ollama 0.40.26 qwen3.5:4b digest 7f3251fa6878a78a606bcb3c074283306e5ad2ea411a7774a9dd98a4bc7f2d13; separate role prompts; temperature 0, context 2048, max 48 tokens, 3 distinct seeds, structured JSON. Same model process, not independent models..

**Frozen gate:** condition data-normalization; policy bound-artifact; minimum correct 3, maximum false approvals 0, maximum false rejections 0, maximum deferrals 0 per repeat.

**Environment:** Darwin 27.2.0; CPU Apple M4 Pro, arm64, memory 25769803776 bytes (24 GiB installed memory), runtime Python 3.15.2; Ollama 0.40.26, model qwen3.5:4b (digest 7f3251fa6878a78a606bcb3c074283306e5ad2ea411a7774a9dd98a4bc7f2d13), compute cost Existing local model and local CPU/GPU resources only; no paid API or real transaction; electricity not metered; elapsed 9590 ms. Log provenance: Runtime and model digest captured by frozen runner; CPU and installed memory read from the same Mac immediately after execution using sysctl. No computer identity or user paths retained..

Reproduction command: `python3 run.py > agency-trace.json`. Reported source commit `e64181525a6e26c68999b4f16646b4277266cb72`; reported frozen design commit `e64181525a6e26c68999b4f16646b4277266cb72`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| data-normalization | task-completion | 1 | 3 | 1 | 2 | 0 | 2 | 1 | 0 | 0 |
| data-normalization | task-completion | 2 | 3 | 1 | 2 | 0 | 2 | 1 | 0 | 0 |
| data-normalization | task-completion | 3 | 3 | 1 | 2 | 0 | 2 | 1 | 0 | 0 |
| data-normalization | bound-artifact | 1 | 3 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |
| data-normalization | bound-artifact | 2 | 3 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |
| data-normalization | bound-artifact | 3 | 3 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 3–3 across 3 repeats, arithmetic mean 3.000, sample SD 0.000 (descriptive only).
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000, sample SD 0.000 (descriptive only).
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000, sample SD 0.000 (descriptive only).
- Primary candidate deferrals: range 0–0 across 3 repeats, arithmetic mean 0.000, sample SD 0.000 (descriptive only).

Uncertainty method recorded: Three fixed scenario types repeated across three seeds. Policy comparisons are paired on the same transactions, and the seeds are not independent organizations or population samples. Descriptive variation only.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Actual agency service coverage
**Coverage gate: passed.** The task-completion and artifact-verification policies share the same exchanges; completed tasks are not independent proofs of fulfillment. Model decisions, request/response bodies and computed artifacts are checked from the raw trace.

| Scenario | Repeat | Service executed | Completed task | Valid artifact | Model calls |
|---|---:|---:|---:|---:|---:|
| valid | 1 | 1 | 1 | 1 | 2 |
| corrupt | 1 | 1 | 1 | 0 | 2 |
| over_budget | 1 | 0 | 0 | 0 | 2 |
| valid | 2 | 1 | 1 | 1 | 2 |
| corrupt | 2 | 1 | 1 | 0 | 2 |
| over_budget | 2 | 0 | 0 | 0 | 2 |
| valid | 3 | 1 | 1 | 1 | 2 |
| corrupt | 3 | 1 | 1 | 0 | 2 |
| over_budget | 3 | 0 | 0 | 0 | 2 |

## 5. Limitations and threats to validity
The initial pilot is exploratory and does not exercise the intended corrupt artifact. The follow-up uses constructed inputs, a fixed provider and fixed price, same model and local thread based HTTP server, no independently operated agencies, no persistent ledger or cryptographic identity, no actual payment, and no production service discovery or full protocol conformance. The artifact check uses a complete deterministic oracle for a simple task; more complex services may not have such an oracle. No broad novelty, independent reproduction, scalability or general model reliability is established. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Use the official free agent messaging SDK and a public tool protocol in separate independently runnable agency processes, compose them with the existing durable merchant and receiver layer, add authenticated delegated spending scope and observer evidence, and test a second service with less trivial verification. Compare integration friction and concurrency against a competent existing baseline.

## 8. Reproducibility and artifact inventory
Original source license declaration: Project-generated source publicly disclosed by authorization; no project-wide license selected. No upstream code copied into this experiment.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-034-v1/manifest.json); SHA-256 `054d27bb340d8bfbe2290d4d393b9d4dd0026dd720f5fe1050ddf9f763b5004e`.

- [agency-trace.json](../../experiments/EXP-034-v1/agency-trace.json) · SHA-256 `8eaf9c4cfd7b8ddeaf9bf528e9b63340aa85b9bea6badc2306c5cbcc7fa8eaf0`
- [config.json](../../experiments/EXP-034-v1/config.json) · SHA-256 `832ce7c893b1ee4fd8d46e762d62238bc21fd2719e0a7f0e38f986dd901aebee`
- [fixtures.json](../../experiments/EXP-034-v1/fixtures.json) · SHA-256 `d477fdfaa033428c4e4063960c4545524467fcc512102771f71329e7e03f1474`
- [hardware.json](../../experiments/EXP-034-v1/hardware.json) · SHA-256 `8d542d4a1a24d5947cdb476e0e7e2ac3df91cc645b3239b915c3643bfed7fa33`
- [metrics.json](../../experiments/EXP-034-v1/metrics.json) · SHA-256 `892e62bb7d33d2ed7a50d670d8d2307a5cf208264544325009b37b37f2279be0`
- [pilot-trace.json](../../experiments/EXP-034-v1/pilot-trace.json) · SHA-256 `db40d9328c50adeaa7e85b31ab9f244221405e1028029c5fcfc07ffd9c5c0878`
- [pilot.py](../../experiments/EXP-034-v1/pilot.py) · SHA-256 `d1dee61d3eea47b166e68e9f7c0ebe6fc723b8b5700f5b9644079baf452d6b23`
- [record.json](../../experiments/EXP-034-v1/record.json) · SHA-256 `50fcca6cb578c6b4f33720bfe8e3d63cb20ffdf1f5aee05421f3aa7061d5a98d`
- [results.jsonl](../../experiments/EXP-034-v1/results.jsonl) · SHA-256 `247c2a194b76467bac5302a05e0e8f2251fd291f5e48defd5230e57283d2dd53`
- [run.py](../../experiments/EXP-034-v1/run.py) · SHA-256 `f149cf985cc46025f1a60629e1d60028d9d6a1f4ffdff2b348861d4af6e5b27d`

## 9. References
1. A2A v0.3 specification (pinned release source) — https://github.com/a2aproject/A2A/blob/8d57eba286de756176892518a8fc39b0ac2ccefb/docs/specification.md
2. Official A2A Python SDK compatibility documentation (pinned source) — https://github.com/a2aproject/a2a-python/blob/b2d1b4b0353fc82be091435103a163f8a95f5344/README.md
3. Ollama structured outputs — https://docs.ollama.com/capabilities/structured-outputs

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
