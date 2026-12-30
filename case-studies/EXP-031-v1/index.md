# EXP-031 rev 1 — Model independent cross domain commitment and evidence

**Date:** 2026-12-30 · **Status:** passed-under-model · **Evidence:** decision-cases-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Does binding a receipt to an authorized service commitment and checking declared independent evidence improve decision correctness compared with trusting the receipt flag alone? This experiment compares receipt-only with bound-evidence under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 13–13 correct decisions per repeat out of 13 matched cases. The fixture labels and failure families are constructed, the keys are public test keys, the identities and clocks are supplied by the harness, and both implementations are authored by the same project. Declared source separation does not establish physical independence. No network, real transactions, independent third party reproduction or production load are tested.

## 1. Introduction
Does binding a receipt to an authorized service commitment and checking declared independent evidence improve decision correctness compared with trusting the receipt flag alone?

Hypothesis: The bounded policy rejects invalid transactions and defers insufficient evidence while retaining legitimate approvals on the matched synthetic grid.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
WebMCP and commerce protocols already provide discovery, checkout and delegated authorization mechanisms. Provenance and message signing are established ideas. This study uses a deliberately weak receipt only comparator rather than implementing existing standards, and does not establish a new protocol or a novel algorithm. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Use synthetic service profiles for software build verification and equipment reservation. Produce test tagged authorization, commitment, receipt and observer records. Execute a receipt flag baseline and commitment bound verifier in Python; independently implement the candidate decision in JavaScript and compare outputs on identical packets. Timing and serialized bytes are recorded for context only.

**Assumptions:** Synthetic actor roles, exact canonical values, trusted fixture clock and declared evidence origins. An absent or conflicting observation cannot justify approval; the test comparator intentionally ignores these controls. Public fixture message authentication does not authenticate real actors.

**Data:** Constructed matched scenarios derived from the fixed definitions in fixtures.json. Each synthetic service has the same adversarial scenario families; labels are visible only to the scoring harness, not the verifier.

**Fixture generation:** python3 run_exp031.py --input fixtures.json --config config.json --output output; fixture creation is deterministic, no external samples.

**Baseline / candidate:** receipt-only / bound-evidence. Conditions: digital-build, equipment-reservation. Repeats: 3. Seeds: 31031, 31031, 31031. Deterministic: True. Model settings: Not applicable; the Python and JavaScript policy implementations do not invoke models. Ollama critique informed the research agenda only..

**Frozen gate:** condition digital-build; policy bound-evidence; minimum correct 12, maximum false approvals 0, maximum false rejections 0, maximum deferrals 4 per repeat.

**Environment:** Linux 6.18.64; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10451402752 bytes visible to OS, runtime Python 3.12.16; v24.24.0, model not applicable; no model inference in experiment, compute cost Local cloud workspace, no paid API or external transaction; energy not metered; elapsed 260 ms. Log provenance: Direct run clock, platform and runtime introspection from the experiment harness; synthetic operating environment..

Reproduction command: `python3 -B run_exp031.py --input fixtures.json --config config.json --output output`. Reported source commit `4be22d7a4bbbe785f7d6938a4024d53dc76daf21`; reported frozen design commit `4be22d7a4bbbe785f7d6938a4024d53dc76daf21`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| digital-build | receipt-only | 1 | 13 | 2 | 7 | 4 | 4 | 9 | 0 | 1 |
| digital-build | receipt-only | 2 | 13 | 2 | 7 | 4 | 4 | 9 | 0 | 1 |
| digital-build | receipt-only | 3 | 13 | 2 | 7 | 4 | 4 | 9 | 0 | 1 |
| digital-build | bound-evidence | 1 | 13 | 2 | 7 | 4 | 13 | 0 | 0 | 4 |
| digital-build | bound-evidence | 2 | 13 | 2 | 7 | 4 | 13 | 0 | 0 | 4 |
| digital-build | bound-evidence | 3 | 13 | 2 | 7 | 4 | 13 | 0 | 0 | 4 |
| equipment-reservation | receipt-only | 1 | 13 | 2 | 7 | 4 | 4 | 9 | 0 | 1 |
| equipment-reservation | receipt-only | 2 | 13 | 2 | 7 | 4 | 4 | 9 | 0 | 1 |
| equipment-reservation | receipt-only | 3 | 13 | 2 | 7 | 4 | 4 | 9 | 0 | 1 |
| equipment-reservation | bound-evidence | 1 | 13 | 2 | 7 | 4 | 13 | 0 | 0 | 4 |
| equipment-reservation | bound-evidence | 2 | 13 | 2 | 7 | 4 | 13 | 0 | 0 | 4 |
| equipment-reservation | bound-evidence | 3 | 13 | 2 | 7 | 4 | 13 | 0 | 0 | 4 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 13–13 across 3 repeats, arithmetic mean 13.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 4–4 across 3 repeats, arithmetic mean 4.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Exact finite constructed case grid; repeated identical inputs test implementation consistency, not population estimates or independently sampled variation.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

## 5. Limitations and threats to validity
The fixture labels and failure families are constructed, the keys are public test keys, the identities and clocks are supplied by the harness, and both implementations are authored by the same project. Declared source separation does not establish physical independence. No network, real transactions, independent third party reproduction or production load are tested. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Evaluate delayed and duplicate transaction messages with actual state transitions and replay protection, then compare a standards compatible adapter and measure scaling using controlled concurrent service requests.

## 8. Reproducibility and artifact inventory
Original source license declaration: Project-generated research fixture and source; public disclosure authorized for this project, no separate open-source license assigned.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-031-v1/manifest.json); SHA-256 `66f466f2f551a38e242f1c7acbb94d5c4eebd93414b6a198a374f30c49b2719e`.

- [PLAN.md](../../experiments/EXP-031-v1/PLAN.md) · SHA-256 `8a71d4f358f05bc599c30ed521713d31c946f8710c60993b3e579addbb64b58c`
- [config.json](../../experiments/EXP-031-v1/config.json) · SHA-256 `b9d0d4216c71cbc6a7dbe92f7b85bea6b26612e4dbea638a877a405e40ee727d`
- [cross_client.json](../../experiments/EXP-031-v1/cross_client.json) · SHA-256 `1564aeb29a2570812db1d4df96c936940f2b91dda4eabd19c3ad2acdfb759a46`
- [fixtures.json](../../experiments/EXP-031-v1/fixtures.json) · SHA-256 `5e676166d6cecd909c3ef6bc1c089e68de95e138335bf4c1c9fd5bfcfb91f13a`
- [hardware.json](../../experiments/EXP-031-v1/hardware.json) · SHA-256 `239d051df851c87ebd18c691188be62fa625174c26eb82f903a3670901db992a`
- [metrics.json](../../experiments/EXP-031-v1/metrics.json) · SHA-256 `56061c0284d0109c0278d0a0712615dbf94c3fa172b138bfc0abc525f47e8c35`
- [packets.jsonl](../../experiments/EXP-031-v1/packets.jsonl) · SHA-256 `c841bc02eedf5563357c55e63dc7bb228ac66b540948fdc17f3c5cb32780eff0`
- [protocol.py](../../experiments/EXP-031-v1/protocol.py) · SHA-256 `56b215e1cb0bc1e1c5ad7025260894d04a17c9b6a0894f2bb28c89b1f17dd95e`
- [record.json](../../experiments/EXP-031-v1/record.json) · SHA-256 `310a0e3b7759d254cd314028716073e3dd1f91016b7f40f886cc761d3370616b`
- [results.jsonl](../../experiments/EXP-031-v1/results.jsonl) · SHA-256 `e8e3e21222ccf0d956e44726f9f97dc5e4f5b6f8ae05a99fd5f469b8a12ea135`
- [run_exp031.py](../../experiments/EXP-031-v1/run_exp031.py) · SHA-256 `3a5b58c7be1de9b95a98ddd6656cf905504ef54705316317c1d85e4079bcb002`
- [timings.json](../../experiments/EXP-031-v1/timings.json) · SHA-256 `68131761b7a4f14e012d382d25b6aca5e5cbe4207271bea95965f411f73ed98a`
- [verify.js](../../experiments/EXP-031-v1/verify.js) · SHA-256 `c111641383a8ce1ef6cc6cba0d3f65fc2094b1fde7be8007626bc1057dbbe4a1`

## 9. References
1. Chrome for Developers — WebMCP modern web guidance — https://developer.chrome.com/docs/modern-web-guidance/guides/webmcp/webmcp
2. Universal Commerce Protocol — specification overview — https://ucp.dev/latest/specification/overview/
3. Agent Payments Protocol — specification — https://ap2-protocol.org/ap2/specification/
4. RFC 9421 — HTTP Message Signatures — https://www.rfc-editor.org/rfc/rfc9421.html
5. W3C PROV Data Model — https://www.w3.org/TR/prov-dm/
6. in-toto specifications — https://in-toto.io/docs/specs/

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
