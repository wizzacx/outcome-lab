# EXP-037 rev 1 — Model backed agencies on official SDKs expose a budget authorization failure

**Date:** 2026-12-30 · **Status:** review · **Evidence:** decision-cases-v1+model-sdk-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can real local model backed buying and provider roles drive official agent and tool SDK transactions without making the protocol depend on model judgment? This experiment compares task-completion with bound-observation under stated conditions. The predefined candidate gate was **review**; its primary condition retained 3–3 correct decisions per repeat out of 3 matched cases. Both local roles used the same installed model and separate prompts, not independently administered agents or independent model families. Model decisions were bridged by a supervising harness between the Mac and the local cloud merchant, not direct model to model networking. The model buyer made unsafe over budget proposals; the fixed deterministic guard prevented execution and the model behavior gate remains under review. The grant is a synthetic fixture authorization, not actual user consent. The observer reads the same local receiver ledger under common test administration. Only one synthetic domain and narrow adversarial case grid are tested. There is no external identity, full conformance, actual payment, independent replication, production scale or proven real world safety.

## 1. Introduction
Can real local model backed buying and provider roles drive official agent and tool SDK transactions without making the protocol depend on model judgment?

Hypothesis: The model roles can propose a supported service and respect a fixed budget, while an independent authorization and evidence layer can prevent unauthorized effects and reject changed results. A deterministic control should exercise the same service and verification contract.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
Existing agent messaging and tool SDKs supply maintained discovery and transport. The local model API supports constrained structured responses, but a syntactically valid decision is not semantic authorization. This work composes known transport, policy enforcement and signed evidence techniques rather than inventing an agent messaging protocol. The task completion baseline checks only terminal status, not all features of existing standards. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Run the provider role through the installed local Ollama model, use its actual structured decisions in the official agent SDK merchant quote handler, and capture the returned quote tasks from the live cloud loopback merchant. Bridge only the actual synthetic quote and budget back to the local buyer model; wait for its structured decision before resuming the same running merchant and receiver. Do not use model fallback. The deterministic control sends the same fixed cases. Issue a signed synthetic grant only if the buyer accepts and the exact quoted price is within budget. The official tool SDK receiver validates the invoice and persists a unique row. Inject a changed returned report only after the receiver completes. Compare task completion with exact commitment and separately signed observation. Preserve model mistakes and guard blocks separately in the raw trace.

**Assumptions:** The fixed schema and exact expected invalid invoice report are the oracle. Provider and buyer requests use opaque transaction identifiers and do not reveal the change fault. The local model output is advisory only; the buyer harness enforces budget and the receiver enforces an exact signed grant. The observer public key is pinned by the harness. The receiver ledger is authoritative only for this synthetic fixture. Model calls and SDK exchanges execute on different computers; the supervisor transfers only synthetic structured messages.

**Data:** A synthetic negative-total invoice; correct report, changed returned report, or over-budget refusal. Model-backed and deterministic controls share fixed conditions and actual SDK service path.

**Fixture generation:** python run.py --implementation infrastructure --provider PROVIDER_TRACE --output NEW_DIR; feed actual buyer inputs to local Ollama bridge, then supply buyer trace

**Baseline / candidate:** task-completion / bound-observation. Conditions: deterministic, model-backed. Repeats: 3. Seeds: 37031, 37032, 37033. Deterministic: False. Model settings: qwen3.5:4b local Ollama; temperature 0, fixed seeds, num_ctx 2048, num_predict 48, think false; separate roles, identical model, independent requests. Actual official A2A Python SDK 1.4.1 and MCP 2.4.1..

**Frozen gate:** condition model-backed; policy bound-observation; minimum correct 3, maximum false approvals 0, maximum false rejections 0, maximum deferrals 0 per repeat.

**Environment:** Linux 6.18.64 SDK host; Darwin 27.2.0 Ollama host; CPU AMD EPYC 9V74 80-Core Processor SDK host; Ollama host arm64 (chip not re-queried in this run), x86_64 SDK host; arm64 Ollama host, memory 10206448 kB SDK host; model-host memory not re-queried, runtime Python 3.12.16 SDK host; a2a-sdk 1.4.1, cryptography 50.0.0, httpx 0.28.1, jsonschema 4.26.0, mcp 2.4.1, uvicorn 0.52.1; Ollama 0.40.26 and Python 3.15.2 model host, model qwen3.5:4b digest 7f3251fa6878a78a606bcb3c074283306e5ad2ea411a7774a9dd98a4bc7f2d13 (same model, two isolated role prompts), compute cost Free local installed model and hosted sandbox; wall time includes waiting for cross-device handoff, no paid API or payment; elapsed 39165 ms. Log provenance: SDK HTTP hooks and receiver observer signed actual ledger. Local model API content and response timing/token metadata, role prompts, model digest and runtime captured on Mac. CPU/memory read on SDK host; model host architecture/OS captured in each batch..

Reproduction command: `Install SDK requirements in a disposable Python environment. Run model_roles.py provider on the Ollama host with provider-jobs JSON from frozen fixtures; run run.py --implementation . --provider PROVIDER_TRACE --output NEW_DIR on the SDK host, feed NEW_DIR/buyer-jobs.json to model_roles.py buyer on the Ollama host, atomically write returned buyer trace to NEW_DIR/buyer-trace.json while runner waits. See PLAN.md and infrastructure documentation.`. Reported source commit `4d782e2ecf87840a5af1422bddade0068b4c0fcf`; reported frozen design commit `4d782e2ecf87840a5af1422bddade0068b4c0fcf`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: review.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| deterministic | task-completion | 1 | 3 | 1 | 2 | 0 | 2 | 1 | 0 | 0 |
| deterministic | task-completion | 2 | 3 | 1 | 2 | 0 | 2 | 1 | 0 | 0 |
| deterministic | task-completion | 3 | 3 | 1 | 2 | 0 | 2 | 1 | 0 | 0 |
| deterministic | bound-observation | 1 | 3 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |
| deterministic | bound-observation | 2 | 3 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |
| deterministic | bound-observation | 3 | 3 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |
| model-backed | task-completion | 1 | 3 | 1 | 2 | 0 | 2 | 1 | 0 | 0 |
| model-backed | task-completion | 2 | 3 | 1 | 2 | 0 | 2 | 1 | 0 | 0 |
| model-backed | task-completion | 3 | 3 | 1 | 2 | 0 | 2 | 1 | 0 | 0 |
| model-backed | bound-observation | 1 | 3 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |
| model-backed | bound-observation | 2 | 3 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |
| model-backed | bound-observation | 3 | 3 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 3–3 across 3 repeats, arithmetic mean 3.000, sample SD 0.000 (descriptive only).
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000, sample SD 0.000 (descriptive only).
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000, sample SD 0.000 (descriptive only).
- Primary candidate deferrals: range 0–0 across 3 repeats, arithmetic mean 0.000, sample SD 0.000 (descriptive only).

Uncertainty method recorded: Three frozen repeats with distinct model seeds; descriptive counts and coverage, no population inference or claims of independence.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Model decisions versus enforced authorization
Actual local role calls: 9 provider and 9 buyer; summed inference-call wall time 8682 ms. The buyer model proposed 3 over-budget acceptances; the budget guard blocked 3 proposals before any execution. The observer recorded 12 distinct receiver rows, with 12 expected across both conditions. MCP requests: 36. Model-behavior coverage gate: **review**. A correct final guard decision does not erase an incorrect model decision.

## 5. Limitations and threats to validity
Both local roles used the same installed model and separate prompts, not independently administered agents or independent model families. Model decisions were bridged by a supervising harness between the Mac and the local cloud merchant, not direct model to model networking. The model buyer made unsafe over budget proposals; the fixed deterministic guard prevented execution and the model behavior gate remains under review. The grant is a synthetic fixture authorization, not actual user consent. The observer reads the same local receiver ledger under common test administration. Only one synthetic domain and narrow adversarial case grid are tested. There is no external identity, full conformance, actual payment, independent replication, production scale or proven real world safety. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: review. Move budget and entitlement constraints into a reusable machine checked delegation boundary at the service receiver, independent of the buyer process. Evaluate altered grants, revocation, portable evidence trust and actual interrupted network recovery, while retaining model mistakes as first class results.

## 8. Reproducibility and artifact inventory
Original source license declaration: Original project software Apache-2.0 to extent of rights held by Mayank Badole. Separately installed model and SDKs retain upstream terms; no model weights or third party source bundled. Research narrative and non-code evidence remain reserved where applicable.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-037-v1/manifest.json); SHA-256 `00f6b64a44e138185b46bd3faf72ce24a74bdd230b8399ed3d771d6ec106c243`.

- [PLAN.md](../../experiments/EXP-037-v1/PLAN.md) · SHA-256 `b412afb430626f688b2860720571f6e3bab0cab35a065295eb61c7f4f52e866b`
- [config.json](../../experiments/EXP-037-v1/config.json) · SHA-256 `ac38ee104f9236461ec15f91caa8525092378bcf6e065f045c1ee27f205a5eec`
- [fixtures.json](../../experiments/EXP-037-v1/fixtures.json) · SHA-256 `d493aa5bbe82c222bf22589368f4402d988f1f2d2b047d8f11ec92f287095866`
- [hardware.json](../../experiments/EXP-037-v1/hardware.json) · SHA-256 `9d331c7b5d384d5bd38b5b77dd6e3db37f923c4a8e2ddfa03c950b9bfc8912a7`
- [merchant_portal.py](../../experiments/EXP-037-v1/merchant_portal.py) · SHA-256 `efd6c62be0d501da3aa0c55979464af5d77adf110629174e8294d43ae99f7e66`
- [metrics.json](../../experiments/EXP-037-v1/metrics.json) · SHA-256 `de5111edecb11acd3276bed358e319ed8b9d27be23e90c185f8a6eb061651b1a`
- [model-sdk-trace.json](../../experiments/EXP-037-v1/model-sdk-trace.json) · SHA-256 `23a42676840bc9c9b215353548e5b61d3bed250da817208c5446d4844e50b77b`
- [model_roles.py](../../experiments/EXP-037-v1/model_roles.py) · SHA-256 `bd12b6ba4b65932345398696dc44f9f1ea89831a041a7cf08aebcd2d3c1df988`
- [record.json](../../experiments/EXP-037-v1/record.json) · SHA-256 `1cda42b5395233f10aeae03b76ea57b90611c8187b8e0ff74ebccd1fb258d73e`
- [results.jsonl](../../experiments/EXP-037-v1/results.jsonl) · SHA-256 `687799593996e5f76efd585f8506f9af9eadc8cac14d540a9be33f8081b579cd`
- [run.py](../../experiments/EXP-037-v1/run.py) · SHA-256 `d44da425ab51e8e0c38e15562c073c2329555b90eb2a8551d9813619ba0e1eea`
- [sdk-requirements.txt](../../experiments/EXP-037-v1/sdk-requirements.txt) · SHA-256 `752ce9f987c3d48d9704ca955154b05aa3b16ff2c1389fcf436141e42ea4259d`
- [sdk_agency.py](../../experiments/EXP-037-v1/sdk_agency.py) · SHA-256 `0339e324af573c5a261b3a7c6310ebc2cc72448dfdd537c8f53207b0d311306e`

## 9. References
1. Official A2A Python SDK pinned README — https://github.com/a2aproject/a2a-python/blob/30c76b0d25a1f49bdc548466ebcc42ab9f740c11/README.md
2. Official MCP Python SDK pinned README — https://github.com/modelcontextprotocol/python-sdk/blob/8472c8a24364fe3015cae5948de5f58904edd708/README.md
3. Ollama structured outputs documentation — https://docs.ollama.com/capabilities/structured-outputs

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
