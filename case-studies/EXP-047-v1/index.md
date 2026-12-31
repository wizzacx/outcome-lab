# EXP-047 rev 1 — Live OAuth authority, revocation and issuer outage

**Date:** 2026-12-31 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+live-authority-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Does an actual existing OAuth authority distinguish current usability from a purely offline signed token check? This experiment compares static with live under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 8–8 correct decisions per repeat out of 8 matched cases. Same test administration, synthetic machine client credentials, ephemeral store, local unprotected admin introspection and dev-only transport. No actual end-user consent, RAR integration, resource effects, cross-service race between introspection and commitment, independently administered firms, real-world fulfillment, or novel mechanism. The static comparator is an offline check, not a capable online revocation service. First frozen source hash recorded locally before scoring; subsequent Git object records source and precedes the independently rerun repeat, not the original scored timing. Saved JWTs and secrets redacted; static decisions are observed and fresh replayed, not verified cryptographically from archived digests.

## 1. Introduction
Does an actual existing OAuth authority distinguish current usability from a purely offline signed token check?

Hypothesis: Offline signature and exact scope can validate captured integrity but not live revocation. Upstream live introspection plus resource scope policy should refuse revoked grants and defer when the issuer cannot be reached.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
OAuth token revocation and introspection are established standards, and Hydra implements actual endpoints. Locally signed scope is complementary integrity evidence, not a substitute for current token activity. Existing online authority addresses this narrow gap; integrating current state into an atomic trusted business effect is separate. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Use official pinned Ory Hydra binary in loopback dev mode with ephemeral synthetic client credentials. Obtain real signed access tokens and public issuer keys, check the static signature and issuer, audience, scope and lifetime, then make actual live token introspection requests. Revoke the correct token and introspect the same digest; expire a token and actually stop the issuer process while a fresh token remains unexpired. Scope and audience remain separate from active status. Repeat the frozen local source in a fresh process. Independently recompute live decisions from sanitized actual HTTP bodies and verify token digest continuity. Redacted token bytes mean static signature verification is reproduced in the fresh program, not asserted verifiable from archived digests.

**Assumptions:** Loopback authorization server and client are trusted fixture roles. Scope and audience are checked by resource-side policy, not inferred from active status. No real credentials retained. Issuer outage means no definitive permission to create a new effect.

**Data:** Eight fixed synthetic case pairs per repeat, actual Ory Hydra HTTP revocation and introspection, recorded static signed JWT decisions. The first independently implemented draft locally hash-froze design before scoring; the root repeated exact source after Git object freeze.

**Fixture generation:** python run.py --hydra PINNED_UPSTREAM_BINARY --out NEW_DIR

**Baseline / candidate:** static / live. Conditions: authority. Repeats: 2. Seeds: 4701, 4702. Deterministic: True. Model settings: No model; actual Ory Hydra v2.3.0, official Linux SQLite binary, PyJWT 2.13.0, memory token store; loopback dev mode..

**Frozen gate:** condition authority; policy live; minimum correct 8, maximum false approvals 0, maximum false rejections 0, maximum deferrals 1 per repeat.

**Environment:** Linux-6.18.64-x86_64-with-glibc2.41; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB, runtime 3.12.16 (main, Dec  8 2026, 22:30:23) [Clang 23.1.3 ]; PyJWT 2.13.0; Hydra Version:    v2.3.0, model No model; actual upstream OAuth integration probe, compute cost No real payment or metered API; elapsed 24463 ms. Log provenance: Second root repeat outer monotonic elapsed; first no exact measured elapsed, both raw dated responses and exact runtime recorded..

Reproduction command: `With the official Hydra binary verified against the release SHA, python research-design/EXP-047-v1/run.py --hydra PATH --out NEW_RESULTS; python tools/authority_introspection_evidence.py NEW_RESULTS`. Reported source commit `cbeb7fee45a41172a189e12de38a495a4a9baff0`; reported frozen design commit `cbeb7fee45a41172a189e12de38a495a4a9baff0`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| authority | static | 1 | 8 | 1 | 6 | 1 | 6 | 2 | 0 | 0 |
| authority | static | 2 | 8 | 1 | 6 | 1 | 6 | 2 | 0 | 0 |
| authority | live | 1 | 8 | 1 | 6 | 1 | 8 | 0 | 0 | 1 |
| authority | live | 2 | 8 | 1 | 6 | 1 | 8 | 0 | 0 | 1 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 8–8 across 2 repeats, arithmetic mean 8.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 2 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 2 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 1–1 across 2 repeats, arithmetic mean 1.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Fixed adversarial cases, two executions under common administration, not sample or security probability. First elapsed not recorded; hardware elapsed is measured second run only.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Actual upstream OAuth authority probe

| Repeat | Cases | Offline allows | Live allows | Live denies | Live holds | Active but scope/audience refused | Same-token revocation | Actual authority outage |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 3 | 1 | 6 | 1 | 2 | 1 | 1 |
| 2 | 8 | 3 | 1 | 6 | 1 | 2 | 1 | 1 |

Actual Ory Hydra introspection and revocation supply the existing live-authority primitive. Offline comparator verified signed JWT scope, issuer, audience and expiry at run time, but cannot observe current revocation or outage; it is not an alternative live authorization server. Redaction intentionally prevents re-verification of archived JWT signatures from their hashes; fresh CI re-executes the actual comparator. No real effects were requested; resource-side atomic revocation enforcement and independent organizations remain open.

## 5. Limitations and threats to validity
Same test administration, synthetic machine client credentials, ephemeral store, local unprotected admin introspection and dev-only transport. No actual end-user consent, RAR integration, resource effects, cross-service race between introspection and commitment, independently administered firms, real-world fulfillment, or novel mechanism. The static comparator is an offline check, not a capable online revocation service. First frozen source hash recorded locally before scoring; subsequent Git object records source and precedes the independently rerun repeat, not the original scored timing. Saved JWTs and secrets redacted; static decisions are observed and fresh replayed, not verified cryptographically from archived digests. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Integrate the established live authority endpoint with exact signed merchant and resource commitments; test publication of revocation between check and durable effect, time spent waiting on a resource lock, explicit hold and retry, durable cross-service interruption and actual separately administered authorities.

## 8. Reproducibility and artifact inventory
Original source license declaration: Project Apache-2.0 and Ory Hydra Apache-2.0; official release checksum verified; no binary or secret redistributed.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-047-v1/manifest.json); SHA-256 `5e46910899f0a5f1fb7440699c83d942a26bdcf20b84cd2a4de4061f0a47d55b`.

- [authority-decisions.jsonl](../../experiments/EXP-047-v1/authority-decisions.jsonl) · SHA-256 `b25145ccd4e35653448e4eca22b40315f9a82cdb73669c5fb33d4a132e9cad4e`
- [config.json](../../experiments/EXP-047-v1/config.json) · SHA-256 `8e41aedc876c8e43340b1b2ba1dc545c220ca1143426f1f011fd68a0f4c56943`
- [fixtures.json](../../experiments/EXP-047-v1/fixtures.json) · SHA-256 `fad50e15b90f19d80113e5fba1a7a1390743a7fbbdd330bc53ffd2f846be1023`
- [hardware.json](../../experiments/EXP-047-v1/hardware.json) · SHA-256 `5e7c763cb682c15684c1cbbca4417d19bdd91d3ff1b55ef302d425529ce74813`
- [metrics.json](../../experiments/EXP-047-v1/metrics.json) · SHA-256 `996f5a804b329798a28e9e64fe18a65914295762f0a74774d37c742fb4803ff6`
- [raw-http.jsonl](../../experiments/EXP-047-v1/raw-http.jsonl) · SHA-256 `2818dac72c83e89d820989f12ad2ce8c9ec403f369127a4a272d15430f5cb6e6`
- [record.json](../../experiments/EXP-047-v1/record.json) · SHA-256 `9551eab70f26441207dedf548e548ae91185206d31cf0c52a79dc25b26787ef8`
- [repeat-authority-decisions.jsonl](../../experiments/EXP-047-v1/repeat-authority-decisions.jsonl) · SHA-256 `a9a27a0195617714c261a5057432e1e2ec55d912b3d702436f3bbbed7b0851f3`
- [repeat-elapsed.json](../../experiments/EXP-047-v1/repeat-elapsed.json) · SHA-256 `e9484d9ef6c744dcafb1eb18cc5d81e8ae87fe6942d427e0c1171ccaff09eeac`
- [repeat-raw-http.jsonl](../../experiments/EXP-047-v1/repeat-raw-http.jsonl) · SHA-256 `a08dde4d2842b6e617d499b7ae4768ce2fda984b958e6ab9b72bc07f27a5db33`
- [repeat-runtime.json](../../experiments/EXP-047-v1/repeat-runtime.json) · SHA-256 `cab9b55b4d4105dfd5799da050183ce1565fd1a4233f0148dc300cb5670759ae`
- [repeat-upstream-metrics.json](../../experiments/EXP-047-v1/repeat-upstream-metrics.json) · SHA-256 `3a0b10353d4de5ac5aea979148b343c46bdf3d490f1a2402ac03bf660276f96c`
- [results.jsonl](../../experiments/EXP-047-v1/results.jsonl) · SHA-256 `2980c283fd0d781b04ddf4577105c248dfeca8caa4c108ef7610fb67358fcb81`
- [run.py](../../experiments/EXP-047-v1/run.py) · SHA-256 `81ea35bf400456e2641d742738088ce0bb850965de9f9f7f5e2c6fb6af7b9858`
- [runtime.json](../../experiments/EXP-047-v1/runtime.json) · SHA-256 `fea9db736dea1d38cdfd3ccc44c3de7aef617c2b6a7bb7e76268255dd9d6d0c2`
- [upstream-metrics.json](../../experiments/EXP-047-v1/upstream-metrics.json) · SHA-256 `3a0b10353d4de5ac5aea979148b343c46bdf3d490f1a2402ac03bf660276f96c`

## 9. References
1. Ory Hydra v2.3.0 release — https://github.com/ory/hydra/releases/tag/v2.3.0
2. Ory Hydra token introspection — https://www.ory.com/docs/hydra/guides/oauth2-token-introspection
3. OAuth token introspection — https://www.rfc-editor.org/rfc/rfc7662
4. OAuth token revocation — https://www.rfc-editor.org/rfc/rfc7009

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
