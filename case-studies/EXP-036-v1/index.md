# EXP-036 rev 1 — Merchant website discovery with separate official client SDKs

**Date:** 2026-12-30 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+merchant-portal-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can a real local merchant website expose a service to separately implemented official agent clients while reporting fulfilled, changed or unknown outcomes correctly? This experiment compares task-completion with bound-observation under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 3–3 correct decisions per repeat out of 3 matched cases. The website and service are local synthetic fixtures on a single host under one test administration. The local issuer allows clients to request fixed fixture authority; browser confirmation is not verified real consent. The signed observer reads the same receiver ledger and is not an independent organization. Only a single invoice service is tested on the website; the earlier cross domain tests are separate. Actual model roles were not available in this run, and no fallback is counted as a model run. No full conformance suite, process loss, revocation, portable identity, real payments, adoption or sustained load is evaluated. Browser checks cover a narrow mobile viewport and do not establish accessibility conformance. The raw network records are parsed payloads, not packet captures.

## 1. Introduction
Can a real local merchant website expose a service to separately implemented official agent clients while reporting fulfilled, changed or unknown outcomes correctly?

Hypothesis: A visible website entry and machine readable agent card can lead ordinary software and human visitors to the same service contract. An observation bound policy should detect changed returns and defer withheld evidence without depending on a model.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
Existing agent cards define discovery and messaging interfaces; the official Python and TypeScript SDKs implement the same protocol independently. The existing tool SDK handles actual receiver communication. This experiment composes those maintained implementations; the custom website link and fixture quote and grant are a narrow application contract, not a new discovery standard. The baseline checks completed tasks rather than all evidence features of upstream protocols. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Run a local merchant website on the actual Python agent SDK server and a separate tool SDK receiver. The webpage links the same origin card and offers a real button that opens a quote review before a synthetic authorization form. Each ordinary SDK peer reads the website link and discovers the card using its own official SDK, sends the same frozen quote and execute operations, and obtains a scoped grant from the deliberately open fixture issuer. The receiver commits a unique SQLite validation result. An observer subprocess independently generates a fixture signing key and reads the ledger. Compare a task completion policy and a policy checking the exact accepted terms, returned artifact and signed observation. Run actual Chromium on a mobile viewport through the visible quote and confirmation controls. Record the HTTP payloads as parsed data, terminal tasks, browser response sequence, rendered report, public signatures, and the final unique rows. Smoke tests exposed a browser origin policy mismatch that was fixed before freezing.

**Assumptions:** The fixture schema and expected invalid invoice report are frozen. The local authority and final observer keys are obtained from the harness. The browser uses a separate observer signature at execution time and the final audit observer signs the same row. No private keys, browser consent tokens, database files or real user records are published. The verifier assumes the receiver ledger and pinned local trust anchor are authoritative for this synthetic service.

**Data:** One frozen invoice below the schema minimum; three service-evidence cases per SDK and repeat, plus a separate browser flow each repeat. Shared actual SDK exchange for both decision policies.

**Fixture generation:** python run.py --implementation . --output NEW_DIRECTORY

**Baseline / candidate:** task-completion / bound-observation. Conditions: python-sdk, typescript-sdk. Repeats: 3. Seeds: 36036, 36036, 36036. Deterministic: True. Model settings: None. Python a2a-sdk 1.4.1 and official TypeScript SDK 1.3.0; MCP 2.4.1; Chromium automated by Playwright; fixed synthetic authority; no model inference..

**Frozen gate:** condition python-sdk; policy bound-observation; minimum correct 3, maximum false approvals 0, maximum false rejections 0, maximum deferrals 1 per repeat.

**Environment:** Linux 6.18.64; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB, runtime Python 3.12.16; a2a-sdk 1.4.1, cryptography 50.0.0, httpx 0.28.1, jsonschema 4.26.0, mcp 2.4.1, uvicorn 0.52.1; Node v24.24.0; TypeScript A2A SDK 1.3.0; Chromium 158.0.8127.0; Playwright Core 1.66.1, model None; ordinary deterministic official SDK clients, compute cost Free installed packages and local hosted sandbox only; no paid API or real payment; elapsed 21944 ms. Log provenance: Actual SDK HTTP hooks, real Chromium responses and visible report, signed observer subprocess, runtime and package logs. Parsed JSON records, no raw packet capture..

Reproduction command: `python -m pip install -r sdk-requirements.txt; npm ci; python run.py --implementation . --output NEW_DIRECTORY`. Reported source commit `89d4e8a627bec90dfc388a3309010183de1b1c8d`; reported frozen design commit `89d4e8a627bec90dfc388a3309010183de1b1c8d`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| python-sdk | task-completion | 1 | 3 | 1 | 1 | 1 | 1 | 2 | 0 | 0 |
| python-sdk | task-completion | 2 | 3 | 1 | 1 | 1 | 1 | 2 | 0 | 0 |
| python-sdk | task-completion | 3 | 3 | 1 | 1 | 1 | 1 | 2 | 0 | 0 |
| python-sdk | bound-observation | 1 | 3 | 1 | 1 | 1 | 3 | 0 | 0 | 1 |
| python-sdk | bound-observation | 2 | 3 | 1 | 1 | 1 | 3 | 0 | 0 | 1 |
| python-sdk | bound-observation | 3 | 3 | 1 | 1 | 1 | 3 | 0 | 0 | 1 |
| typescript-sdk | task-completion | 1 | 3 | 1 | 1 | 1 | 1 | 2 | 0 | 0 |
| typescript-sdk | task-completion | 2 | 3 | 1 | 1 | 1 | 1 | 2 | 0 | 0 |
| typescript-sdk | task-completion | 3 | 3 | 1 | 1 | 1 | 1 | 2 | 0 | 0 |
| typescript-sdk | bound-observation | 1 | 3 | 1 | 1 | 1 | 3 | 0 | 0 | 1 |
| typescript-sdk | bound-observation | 2 | 3 | 1 | 1 | 1 | 3 | 0 | 0 | 1 |
| typescript-sdk | bound-observation | 3 | 3 | 1 | 1 | 1 | 3 | 0 | 0 | 1 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 3–3 across 3 repeats, arithmetic mean 3.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 1–1 across 3 repeats, arithmetic mean 1.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Fixed constructed case grid and repeated deterministic disposition checks; timing is descriptive only, no independent population inference.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Actual website and cross-SDK coverage
Both official SDKs discovered the same local merchant card and extracted completed task artifacts for all 18 peer transactions. 3 of 3 real Chromium browser journeys reached the verified-result page after quote review and explicit synthetic authorization; 3 had no horizontal overflow at the fixed mobile viewport. The final separate observer recorded 21 unique effects across peer and browser runs; 63 MCP HTTP requests. This is a transport interoperability check, not full conformance. The model-backed condition was not run.

## 5. Limitations and threats to validity
The website and service are local synthetic fixtures on a single host under one test administration. The local issuer allows clients to request fixed fixture authority; browser confirmation is not verified real consent. The signed observer reads the same receiver ledger and is not an independent organization. Only a single invoice service is tested on the website; the earlier cross domain tests are separate. Actual model roles were not available in this run, and no fallback is counted as a model run. No full conformance suite, process loss, revocation, portable identity, real payments, adoption or sustained load is evaluated. Browser checks cover a narrow mobile viewport and do not establish accessibility conformance. The raw network records are parsed payloads, not packet captures. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Combine the actual local model roles with the official SDK merchant website when available, add portable standard evidence, and test delegated authority, revocation, actual network and process interruption and independent service deployment.

## 8. Reproducibility and artifact inventory
Original source license declaration: Original project software is Apache-2.0 to the extent held by Mayank Badole; separate upstream packages retain their own terms. Research narrative and non-code evidence remain reserved where applicable. No upstream package code or browser binary bundled.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-036-v1/manifest.json); SHA-256 `d001f8475920e415941bd55d3002ed9eb80c8355d60f1672b75690fc1264e506`.

- [PLAN.md](../../experiments/EXP-036-v1/PLAN.md) · SHA-256 `95294830d9c47518cebee4063302fa1828d38d8169daec132b823ebe61ca32b3`
- [browser-test.mjs](../../experiments/EXP-036-v1/browser-test.mjs) · SHA-256 `37a1cbb3887282f019a4e9baff60de1c608116d79ef2849fbfbb9c894ba74dff`
- [config.json](../../experiments/EXP-036-v1/config.json) · SHA-256 `7d3449ee1e039418e8b5d3b8ef1a24cd1921e2d201a0fe1220e5fa9907949605`
- [fixtures.json](../../experiments/EXP-036-v1/fixtures.json) · SHA-256 `8d8f5fe5a7d2314e93ccd23bec5d210ead91076ea5d89f4f74abcbc041b2bca4`
- [hardware.json](../../experiments/EXP-036-v1/hardware.json) · SHA-256 `c6f4cbe2e99c2186703b746581cc7f2c09d64cfbb9b3c7d30ff5c98a43511ce3`
- [merchant_portal.py](../../experiments/EXP-036-v1/merchant_portal.py) · SHA-256 `8a2a0048888f30cee5c6378a04181daa32cb6667978e882148317dffe8370ad8`
- [metrics.json](../../experiments/EXP-036-v1/metrics.json) · SHA-256 `43d0e3658a0c43b5c07fea09fde2639fdf889f86d552f5ca878d40fdf214bc98`
- [package-lock.json](../../experiments/EXP-036-v1/package-lock.json) · SHA-256 `caa688fc45a020546e6ef163f2d9d53a78bfdeb0f54afcf5eefa42707fcff0ab`
- [package.json](../../experiments/EXP-036-v1/package.json) · SHA-256 `9a91d79fa965686916dd3a21e1aa30c1d6d673c767ed9384c46e7a75546e7d88`
- [peer.mjs](../../experiments/EXP-036-v1/peer.mjs) · SHA-256 `f81b5a3ecb89711e03a520a855701ada6a83d81027188ab49d9ba5524817b27b`
- [portal-trace.json](../../experiments/EXP-036-v1/portal-trace.json) · SHA-256 `0b2958884d80d5f51c67cb212b412ae979d641e55f9a0849633f84831a3d59ef`
- [record.json](../../experiments/EXP-036-v1/record.json) · SHA-256 `6833f2e7ff891216ce7afe5f28af794deb2dedba986dfecc309f8107219fe2df`
- [results.jsonl](../../experiments/EXP-036-v1/results.jsonl) · SHA-256 `3854ae9c06b720cc645cef3836bdd033b228f2531abd709dbe94cf545849e3cd`
- [run.py](../../experiments/EXP-036-v1/run.py) · SHA-256 `0104e51601d67ebd25082faeebe102cec0a7e759cfa8d956d0a28eebfdafc039`
- [sdk-requirements.txt](../../experiments/EXP-036-v1/sdk-requirements.txt) · SHA-256 `752ce9f987c3d48d9704ca955154b05aa3b16ff2c1389fcf436141e42ea4259d`
- [sdk_agency.py](../../experiments/EXP-036-v1/sdk_agency.py) · SHA-256 `97b22e2ed54af8245110027f80ae8e1e950005f8100e4bca69cae0548d4aa707`

## 9. References
1. Official A2A Python SDK v1.4.1 pinned README — https://github.com/a2aproject/a2a-python/blob/30c76b0d25a1f49bdc548466ebcc42ab9f740c11/README.md
2. Official A2A TypeScript SDK v1.3.0 README — https://github.com/a2aproject/a2a-js/blob/29417a5bb4038f804f310ce4fffd267a9375aa90/README.md
3. Official A2A TypeScript SDK client factory — https://github.com/a2aproject/a2a-js/blob/29417a5bb4038f804f310ce4fffd267a9375aa90/src/client/factory.ts
4. Official MCP Python SDK pinned README — https://github.com/modelcontextprotocol/python-sdk/blob/8472c8a24364fe3015cae5948de5f58904edd708/README.md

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
