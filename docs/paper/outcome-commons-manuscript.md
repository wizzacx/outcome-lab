---
title: "Outcome Commons: an empirical study of governed agent-to-business transactions"
author: "Research led by Mayank Badole"
date: "1 January 2027 · repository manuscript v0.1"
geometry: margin=0.9in
fontsize: 10pt
colorlinks: true
linkcolor: teal
urlcolor: teal
---

**Status.** Open research manuscript; not peer reviewed, submitted to a venue, independently replicated or standards certified. AI-assisted experimentation and drafting. Author review of this manuscript has not been established.

## Abstract

Can heterogeneous agents discover a business, agree exact terms, act within delegated authority and independently verify a service outcome? We synthesize bounded, paired local experiments with competent existing standards. Manual and generated UBL/in-toto policies classified 96/96 constructed cases per arm, with no false confirmations under the tested witness assumption. Direct and JSON Pointer mappings classified 48/48 per arm. A resource-local lease permitted eight effects following actual issuer revocation that a live policy blocked; neither arm duplicated effects or acted after effective resource-local revocation. Issuance-relative signed token-status caching reduced a constructed 128-check workload from 128 HTTP requests to two, but admitted two revoked credential statuses across two matrix runs. Existing components suffice for the tested functions; a foundational protocol gap and reduced human integration cost remain unproved. Independent businesses and truthful domain evidence are the decisive next tests.

## 1. Introduction

Business services should be discoverable and actionable by compatible software without requiring one AI supplier or ontology. A discoverable entry point is not sufficient: an agent might exceed a customer's budget, bypass the merchant's promise, race another order, or claim completion without delivering the agreed service. We investigate whether a reusable transaction boundary offers measurable benefits beyond capable compositions of existing standards.

The contribution is an evidence-led research artifact, not a new cryptographic or business protocol: (1) paired comparisons with existing document, evidence and mapping components; (2) negative controls that expose authority freshness, effect ordering and witness-truth limits; and (3) a reproducible operator-trial handoff and a decision on routine credential-status caching. This manuscript retrospectively consolidates selected studies; the individual experimental designs were hashed before their respective scored runs, rather than externally preregistered.

## 2. Background and architecture

[UBL 2.5][1] provides standardized order and receipt document structures, while [in-toto][2] verifies signed policy layouts and linked artifacts. [JSON Pointer][3] extracts a field without establishing semantic equivalence. [OAuth token introspection][4] and [revocation][5] concern authorization state; [Token Status List][6] represents published credential status with freshness choices. [SD-JWT][7] enables selective disclosure, while [TLS 1.3][8] authenticates transport peers under a configured trust model. Each is reused at its respective boundary, not replaced by an Outcome Commons-specific cryptographic format.

The proposed composition separates website discovery, semantic agreement, routine credential appraisal, exact scoped live authority, signed merchant commitment, resource-side protected state transition, and contract-derived verification of externally observed outcome. Models may propose actions; the deterministic boundary decides whether to authorize an effect. Verification cannot create physical truth from signatures alone.

![Figure 1. Proposed transaction and evidence boundaries. The cached status list supports routine credential checks, not authorization of irreversible effects. Bounded local evidence is distinct from the still-open independent-business acceptance gate.](../figures/transaction-boundaries.svg){width=100%}

The cached routine policy checks issuer, signature, required status-list reference, signed expiry and issuance-based freshness, with an additional local maximum age. A refresh failure at the freshness deadline yields a hold, not a permission. This is separate from live scoped transaction authority and resource-local ordering.

## 3. Methodology

This is a retrospective synthesis of constructed fixtures, not a pooled statistical benchmark. Each main contrast repeats a known case grid in two fresh executions with separate disposable keys and processes under one administrator. Case rows are paired by domain and fault. No human operator time or real purchases are measured; no machine-learning model executes the selected comparisons. Source hashes, exact package versions, environment/provenance and raw observations remain in each experiment's repository directory.

- **Service evidence.** Official UBL 2.5 XSD plus actual in-toto 3.1; 12 cases × two domains (normalized strings and a synthetic custody token) × two repetitions per run. A buyer signs a contract-specific policy; a merchant signs linked claims; a separately keyed local witness retrieves actual bytes from an HTTP service and signs the observation. Both individually authored and generated policies use the same full verifier and semantic gate. Wrong agreement, wrong witness, stale policy, altered bytes and missing artifacts test refusal and explicit uncertainty. See [frozen design and source](../../research-design/service-evidence/README.md).
- **Mapping and revision.** Two synthetic catalog variants × two arms × 12 cases per run. Compare direct Python extraction/manual layout with JSON Pointer 3.2.0/compiled layout. Both share an explicit crosswalk, strict UTC normalization, exact signed parent binding, UBL/in-toto checks and actual mutual TLS. Cases include schema revision, term revision, unknown mappings, signed wrong-parent and signed wrong-window results. See [design and source](../../research-design/held-out-vocab/README.md).
- **Authority and durable effects.** Actual Ory Hydra 2.3.0, PostgreSQL 16.2, separate HTTP processes and signing keys. Thirteen modes × two repetitions × two arms per revised run. Both arms verify signed exact agreement, commitment and token digest; the live arm checks current OAuth state after acquiring the resource row lock, the lease arm uses a previously checked, expiry-bound permit. Both recheck deadline and enforce atomic resource-local state transition. Actual issuer stop, revoked tokens, interrupted revocation delivery, response loss, lock wait and retries exercise boundaries. See [design and retained initial run](../../research-design/authority-effect-integration/README.md).
- **Credential status.** Actual pinned `@owf/token-status-list@0.12.0` and a separate HTTP issuer child process. Sixteen cases × four policies per run compare authenticated individual online status, live shared-list retrieval, fetch-relative cache TTL and issuance-relative cache TTL. The status list carries 8,192 two-bit entries; the clock is logical. An old list is issued at 0, fetched at +2 with signed TTL 5; revocation is unpublished at +4, new list issued +5 and checked +6. Both caches bound freshness by signed expiry and local age; outage and malformed/replayed tokens are tested. A separate 128-valid-credential workload per policy per run uses two shared list URLs. Response body bytes and query identifiers are counted, not transport overhead or throughput. See [frozen plan and pinned package](../../research-design/token-status-list/README.md).
- **Disclosure and witness truth.** Two domains × 14 modes × three signed evidence approaches per run: full JWS, issuer-projected JWS and actual pinned SD-JWT Python implementation. Same signed agreement, challenge, holder binding, predicates and strict application validation. Post-score deliberately dishonest-witness tests are separate from the frozen matrix. See [design and probes](../../research-design/selective-evidence/README.md).

The benchmark denominators are constructed decisions, not independent customer samples. “Correct” means the expected disposition under the stated test oracle. A status allow despite ground-truth revocation is a failure against current status even where consistent with snapshot policy. An observed HTTP 404 cannot prove perpetual nondelivery; a valid synthetic token is not physical handover.

## 4. Results

### 4.1 Service evidence and mapping

| Experiment / outcome | Manual | Compiled / pointer |
| --- | ---: | ---: |
| Service: correct decisions | 96/96 | 96/96 |
| Service: confirmed | 8 | 8 |
| Service: invalid | 56 | 56 |
| Service: unknown / not observed | 8 / 8 | 8 / 8 |
| Service: not due / canceled | 8 / 8 | 8 / 8 |
| Service: false confirmation | 0 | 0 |
| Mapping: correct decisions | 48/48 | 48/48 |
| Mapping: confirmed | 12 | 12 |
| Mapping: held before signing | 20 | 20 |
| Mapping: wrong parent / window | 4 / 4 | 4 / 4 |
| Mapping: unknown / not observed | 4 / 4 | 4 / 4 |
| Mapping: false confirmation | 0 | 0 |

Table 1. Two complete revised runs; per-arm denominators. Source: [service run 1](../../research-design/service-evidence/results/metrics.json), [run 2](../../research-design/service-evidence/results-repeat/metrics.json), with [paired signed traces and byte-size analysis](../../research-design/service-evidence/README.md); [mapping run 1](../../research-design/held-out-vocab/results/metrics.json), [run 2](../../research-design/held-out-vocab/results-repeat/metrics.json).

The manually authored and generated UBL/in-toto policies were byte-identical in 96/96 paired cases. Median policy-plus-evidence size was 8,412 bytes in both arms, excluding framing; timing order was fixed, so no speedup is inferred. All 264 schema-valid XML documents included semantically invalid examples. Across mapping arms, 8 validly signed wrong-window outcomes were refused, even though witness bytes matched the merchant's signed artifact; 8 signed wrong-parent revisions were refused. Signature and schema validity do not establish fulfillment.

### 4.2 Authority and effect ordering

| Resource effect metric | Live | Lease |
| --- | ---: | ---: |
| Cases | 52 | 52 |
| Durable effects | 8 | 20 |
| Effects after issuer revocation | 0 | 8 |
| Effects during issuer outage | 0 | 4 |
| Outage unresolved | 4 | 0 |
| Effective revocation before consumption | 4 | 4 |
| Fault reconciled | 8 | 8 |
| Short lease expiry denied | 4 | 4 |
| JWT expiry denied | 4 | 4 |
| Effects after effective revocation (both arms) | 0 | combined |
| Duplicates (both arms) | 0 | combined |

Table 2. Across both revised runs, the live and lease policies shared the same local transaction boundary. Source: [run 1](../../research-design/authority-effect-integration/results/metrics.json), [run 2](../../research-design/authority-effect-integration/results-repeat/metrics.json).

Live checks blocked prior issuer revocations in this grid, but do not solve the remote check-to-write race: an earlier [live-effect boundary experiment](../../research-design/live-effect-boundary/README.md) deliberately revoked after the check and before the write; the live arm still recorded four effects across two runs. A subsequent resource-local revocation barrier used existing database ordering and distinguished request acceptance from confirmed effective revocation. Its [results](../../research-design/revocation-barrier/README.md) show zero effects after effective resource revocation and zero duplicates in 120 constructed decisions. This supports explicit cutoff and ordering at the protected resource, not atomic global revocation.

### 4.3 Credential-status freshness and request observability

| Disposition | Direct | Live list | Fetch TTL | Issued TTL |
| --- | ---: | ---: | ---: | ---: |
| Planned decisions | 32/32 | 32/32 | 32/32 | 32/32 |
| Stale revoked allows | 0 | 2 | 4 | 2 |
| Holds | 8 | 18 | 16 | 16 |
| Precheck rejects | 4 | 4 | 4 | 4 |
| Final HTTP requests | 28 | 28 | 20 | 22 |

Table 3. Sixteen scenarios per policy in each of two runs. Planned decision counts include knowingly stale snapshot allows. Source: [run 1](../../research-design/token-status-list/results/metrics.json), [run 2](../../research-design/token-status-list/results-repeat/metrics.json). These are credential-status dispositions, not durable service effects.

| Workload measure | Direct | Live list | Fetch TTL | Issued TTL |
| --- | ---: | ---: | ---: | ---: |
| Checks | 128 | 128 | 128 | 128 |
| Allows | 128 | 128 | 128 | 128 |
| HTTP requests | 128 | 128 | 2 | 2 |
| Response body bytes | 47212 | 47232 | 738 | 738 |
| Individual IDs visible | 128 | 0 | 0 | 0 |

Table 4. Identical workload metrics per fresh run; 128 checks per arm per run. Actual HTTP body bytes exclude framing. Source: same two metric files as Table 3.

An unpublished revocation remained invisible even to a newly retrieved list. Issuance-relative caching refreshed earlier than fetch-relative caching in the tested publish sequence, while matching its HTTP request and response-size metrics on a separate valid workload. Both cache policies held on refresh outage after deadline. Shared list requests exposed no individual credential ID at the measured status endpoint, but URI/index, timing and IP may enable correlation. No anonymity, real load performance, end-to-end latency, production security or complete RFC conformance was established.

### 4.4 Privacy and independent evidence

| Decision or measure | Full | Projected | SD-JWT |
| --- | ---: | ---: | ---: |
| Correct decisions | 56/56 | 56/56 | 56/56 |
| Confirmed | 4 | 4 | 4 |
| Held | 4 | 4 | 4 |
| Invalid | 8 | 8 | 8 |
| Rejected | 40 | 40 | 40 |
| False confirmations | 0 | 0 | 0 |
| Plaintext business claims | 9 | 4 | 4 |
| Median valid compact bytes | 1265.5 | 1064.5 | 1866.5 |

Table 5. Both fresh runs, per arm. Source: [run 1](../../research-design/selective-evidence/results/metrics.json), [run 2](../../research-design/selective-evidence/results-repeat/metrics.json).

All three approaches had zero false confirmations within their frozen truthful-witness matrix. In separate post-score controls, all 12/12 dishonest-witness cases falsely confirmed when an authorized witness signed expected facts despite wrong actual HTTP state ([raw check and negative-control report](../../research-design/selective-evidence/README.md)). Signed holder-selected disclosure is useful but is not independent observation. An operator handoff rehearsal used distinct signing/TLS keys and an actual TLS server, classified 80/80 local scenarios and replayed 64 applicable cases using only public artifacts after removing role keys and servers ([operator report](../../research-design/operator-handoff/README.md)). This is a runnable next-step kit, not independent organizational adoption.

## 5. Limitations and threats to validity

Local processes, keys and storage do not constitute separate administrators. Fixtures, crosswalks, truth labels and comparison implementations were selected by the experimental authors. The semantic gate is shared between mapping/evidence arms. Repeated grids preserve deterministic outcome counts but are not independent samples from a business population; no confidence interval or inferential statistic is justified. Results do not establish model independence across all providers, legal settlement, global fencing, production PKI, sustained scalability or effectiveness against arbitrary hostile inputs. Clock bounds and mock services are specific to each trial. A dishonest trusted witness defeats signatures, while an unavailable source constrains availability. Technical correctness alone cannot establish value: no observed human integration or maintenance labor was compared.

## 6. Discussion

The evidence narrows the viable contribution to an open integration profile and a testable boundary, not a universal new protocol. Existing standards provide shared fields, policy verification, authorization, durable ordering and status transport. Where a typed profile generated the same policy, the proper next question is whether it reduces independently measured work, not whether it can beat an intentionally weaker verifier.

We adopt issuance-relative signed status-list caching for routine credential checks, with mandatory refresh or hold at the minimum applicable freshness deadline. This preserves the observed small request count advantage without extending snapshot validity from its fetch time. The stale-revocation cases explicitly limit that decision. Do not use this cache as sufficient authority for an irreversible business action. The existing live scope check plus a resource-local ordering policy must be separately enforced; a cross-administrator cutoff still needs agreement and evidence.

## 7. Conclusion and next experiment

**Verdict: foundational necessity and reduced integration friction are not demonstrated.** Adopt tested existing mechanisms where they suffice. The falsifiable next experiment recruits consenting independent operators with different internal vocabularies and key stores. Both arms use competent existing transport, scope, commitment and evidence verification. Counterbalance direct manual mapping and the profile under identical time limits and role-separated held-out revisions; preserve active/waiting time, assistance, errors, holds and independent outcomes. An independent reviewer derives an acceptance check from the agreed contract and appraises evidence outside the receiver database. Include truthful and contested fulfillment, revocation and outage reconciliation. A profile benefit is supported only if comparable independent correctness and lower measured integration or maintenance effort are observed, without relaxing the evidence gate; parity or worse must remain a negative finding.

No participant has been recruited or enrolled. See the [operator quickstart](../../research-design/operator-handoff/QUICKSTART.md), [held-out task design](../../research-design/held-out-vocab/operator-study/README.md), and [study-wide acceptance gates](../../STUDY_SCOPE.md).

## 8. Reproducibility and availability

All selected case directories preserve scoped plans, manifests and raw local results; exact fresh execution and audit commands are in their linked README files. In a checkout of this manuscript's repository version, run `python3 docs/paper/build.py --check` from the root to rederive the tables from the two sets of checked-in metrics and compare the canonical Markdown. Run `python3 docs/paper/build.py --pdf` to generate the typeset PDF; required local tools are Python 3, Pandoc and the WeasyPrint Python package (with its documented system libraries). Source and artifact hashes, pinned dependencies, software/hardware provenance and exact case semantics are linked above. Ephemeral secrets are excluded. Historical cryptographic verification is not new authorization, and public-only reappraisal is not independent replication.

## References

[1] OASIS, *Universal Business Language 2.5*, official specification. <https://docs.oasis-open.org/ubl/os-UBL-2.5/UBL-2.5.html>

[2] in-toto project, *Verification implementation*, v3.1.0 source. <https://github.com/in-toto/in-toto/blob/c82fe5d21aaa61c7f1a213db20a46f10bb3f411a/in_toto/verifylib.py>

[3] IETF, RFC 6901, *JavaScript Object Notation (JSON) Pointer*. <https://www.rfc-editor.org/rfc/rfc6901.html>

[4] IETF, RFC 7662, *OAuth 2.0 Token Introspection*. <https://www.rfc-editor.org/rfc/rfc7662.html>

[5] IETF, RFC 7009, *OAuth 2.0 Token Revocation*. <https://www.rfc-editor.org/rfc/rfc7009.html>

[6] IETF, RFC 10100, *Token Status List*. <https://www.rfc-editor.org/rfc/rfc10100.html>

[7] IETF, RFC 9901, *Selective Disclosure for JWTs (SD-JWT)*. <https://www.rfc-editor.org/rfc/rfc9901.html>

[8] IETF, RFC 9846, *The Transport Layer Security (TLS) Protocol Version 1.3*. <https://www.rfc-editor.org/info/rfc9846/>

## Artifact checklist

| Criterion | Status |
| --- | --- |
| Explicit paired baselines, scope and boundaries | Yes, individual plans and cases |
| Raw results, pinned source and reproduction commands | Yes, experiment directories |
| Descriptive counts and negative results | Yes; no population inference |
| Independent implementation of every comparator | Partial; shared gates disclosed |
| Independently administered business / external truth | No |
| Measured human integration or maintenance cost | No |
| Production security or scalability assessment | No |
| Peer review, independent audit, ACM badges | No |

[1]: https://docs.oasis-open.org/ubl/os-UBL-2.5/UBL-2.5.html
[2]: https://github.com/in-toto/in-toto/blob/c82fe5d21aaa61c7f1a213db20a46f10bb3f411a/in_toto/verifylib.py
[3]: https://www.rfc-editor.org/rfc/rfc6901.html
[4]: https://www.rfc-editor.org/rfc/rfc7662.html
[5]: https://www.rfc-editor.org/rfc/rfc7009.html
[6]: https://www.rfc-editor.org/rfc/rfc10100.html
[7]: https://www.rfc-editor.org/rfc/rfc9901.html
[8]: https://www.rfc-editor.org/info/rfc9846/
