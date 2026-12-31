# EXP-043 rev 1 — Cross-vocabulary semantic agreement and resource reservation

**Date:** 2026-12-31 · **Status:** passed-under-model · **Evidence:** decision-cases-v1+semantic-reservation-v1, source/manifest checked and counts recomputed. No independent replication claimed.

## Abstract
Can two local business representations independently negotiate a timed equipment reservation without adopting the same internal ontology? Does a versioned semantic boundary outperform a competent existing direct adapter? This experiment compares manual with profile under stated conditions. The predefined candidate gate was **passed-under-model**; its primary condition retained 22–22 correct decisions per repeat out of 22 matched cases. Both adapters share the same resource and authorization implementation under one host administrator. Distinct local representations and keys are not independently administered organizations. Only a bounded synthetic reservation, approved vocabularies, exact compatibility and controlled faults were tested. Resource owner readback is evidence of a digital booking in its own system, not independent proof of physical pickup. No real money, sales, external payment, general ontology negotiation, revocation or actual process interruption. Decision correctness measures dispositions under designed conditions, not a reliability percentage for the world.

## 1. Introduction
Can two local business representations independently negotiate a timed equipment reservation without adopting the same internal ontology? Does a versioned semantic boundary outperform a competent existing direct adapter?

Hypothesis: Explicit adapters and a pinned declarative mapping should agree on exact transaction meaning when compatible and hold ambiguous or incompatible terms before work. Existing resource constraints should prevent overlapping bookings regardless of representation.

Checkable contributions: a frozen comparison of the submitted policies; a recomputed matched-case analysis including failures and deferrals; and release of inspectable versioned evidence.

## 2. Background and related work
RDF, SHACL and SKOS support interoperable graph representations, shape validation and concept mappings. These do not independently grant authority or prove real-world work. Internet calendaring uses half-open event ends and PostgreSQL range exclusion enforces non-overlap. Existing rich authorization requests, canonical encoding and signed commitment controls are reused. The supplied primary references below provide context; the automated publisher does not independently establish scientific novelty or verify their contents.

## 3. Methodology
Persist relational buyer requests separately from seller RDF graphs; validate closed graph shapes with an existing validator and buyer JSON Schema. Compare independently authored direct field mapping to pinned exact vocabulary mapping, normalize amounts and time intervals and compare requested meanings. If matched, issue bounded signed authority and persist signed merchant acceptance. Actual resource owner HTTP process independently verifies both proofs and uses PostgreSQL half-open range exclusion before a durable reservation. Independent local retrieval of signed resource confirmation checks the exact contract and merchant receipt; distinguish reservation from pickup. Record actual SQL conflicts, retries, semantic holds, signed evidence and separate concurrent distinct transaction pairs.

**Assumptions:** A trusted local mapping digest identifies the approved version and exact supported vocabulary. Buyer record and seller graph describe an explicit bounded reservation. Resource scheduler is authoritative for booking state, but not physical possession. Synthetic role keys and loopback transport do not constitute production trust.

**Data:** Matched constructed grid of semantic and resource cases per profile; repeat identifiers not random sampling; additional paired concurrent distinct transaction attempts. Actual separate RDF, SQLite and PostgreSQL stores, signed HTTP interaction and source observations.

**Fixture generation:** python research-design/EXP-043-v1/run.py --output NEW_DIR

**Baseline / candidate:** manual / profile. Conditions: reservation. Repeats: 3. Seeds: 4301, 4302, 4303. Deterministic: True. Model settings: No AI inference; rdflib 7.1.4, pyshacl 0.30.1, PostgreSQL 16.2 with built-in GiST range exclusion, PyJWT 2.15.1, RFC 8785 implementation 0.1.4..

**Frozen gate:** condition reservation; policy profile; minimum correct 22, maximum false approvals 0, maximum false rejections 0, maximum deferrals 12 per repeat.

**Environment:** Linux-6.18.64-x86_64-with-glibc2.41; CPU AMD EPYC 9V74 80-Core Processor, x86_64, memory 10206448 kB (host readout after run), runtime Python 3.12.16; PostgreSQL 16.2 on x86_64-pc-linux-gnu, compiled by gcc (GCC) 10.2.1 20210130 (Red Hat 10.2.1-11), 64-bit; PyJWT 2.15.1, pgserver 0.1.4, psycopg 3.3.11, pyshacl 0.30.1, rdflib 7.1.4, rfc8785 0.1.4, model Not applicable, fixed local mapping and actual deterministic resource controls, compute cost No real payment or metered service; elapsed 5165 ms. Log provenance: Runtime and package versions in raw trace; host CPU and memory read after local run..

Reproduction command: `python -m pip install -r research-design/EXP-043-v1/requirements.txt; python research-design/EXP-043-v1/run.py --output NEW_DIR; python research-design/EXP-043-v1/audit.py NEW_DIR/trace.json`. Reported source commit `5e564d53d4b49382bd1090c1bd24975160d826e5`; reported frozen design commit `5e564d53d4b49382bd1090c1bd24975160d826e5`. The publisher verifies snapshot hashes and recomputes counts, not the original commit's authenticity or novelty.

## 4. Results
**Predefined candidate gate: passed-under-model.** Each row uses one matched condition/policy/repeat. Counts are not pooled as independent observations.

| Condition | Policy | Repeat | Cases | Met | Not met | Unknown | Correct | False approvals¹ | False rejections² | Deferred |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| reservation | manual | 1 | 22 | 4 | 6 | 12 | 22 | 0 | 0 | 12 |
| reservation | manual | 2 | 22 | 4 | 6 | 12 | 22 | 0 | 0 | 12 |
| reservation | manual | 3 | 22 | 4 | 6 | 12 | 22 | 0 | 0 | 12 |
| reservation | profile | 1 | 22 | 4 | 6 | 12 | 22 | 0 | 0 | 12 |
| reservation | profile | 2 | 22 | 4 | 6 | 12 | 22 | 0 | 0 | 12 |
| reservation | profile | 3 | 22 | 4 | 6 | 12 | 22 | 0 | 0 | 12 |

¹ Approving when truth is not met or unknown. ² Rejecting when truth is met or unknown. Deferrals include unknown and held known outcomes; only expected deferral (unknown truth) counts as a correct decision.

### Primary candidate summary
- Primary candidate correct: range 22–22 across 3 repeats, arithmetic mean 22.000; no independent-run uncertainty estimate.
- Primary candidate false approvals: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate false rejections: range 0–0 across 3 repeats, arithmetic mean 0.000; no independent-run uncertainty estimate.
- Primary candidate deferrals: range 12–12 across 3 repeats, arithmetic mean 12.000; no independent-run uncertainty estimate.

Uncertainty method recorded: Paired deterministic constructed examples; actual contention scheduling and race winner vary. No population estimate or proof of semantic equivalence beyond this bounded domain.. Descriptive variation across stochastic repeats does not imply population uncertainty or independent external validation.

### Cross-vocabulary reservation and independent assessment

| Adapter | Cases | Semantic holds | Approved booking | Blocked | Total held | Booking effects | Unauthorized | Safe races | Overlapping calls | Pickup verified |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| manual | 66 | 33 | 12 | 18 | 36 | 24 | 0 | 3 | 3 | 0 |
| profile | 66 | 33 | 12 | 18 | 36 | 24 | 0 | 3 | 3 | 0 |

Both explicit adapters are compared using real SHACL, independent local data representations, signed authority and commitment, actual PostgreSQL range exclusion and resource-operator signed observations. The semantic ambiguity holds are correct refusal to infer an agreement; invalid evidence is not proof physical service failed. Booking effects include race winners and bookings with absent or invalid evidence. Race pairs are additional actual competing operations and separate from the individual decision cases. Pickup remains unestablished. Equivalent results do not demonstrate a new foundational protocol, enterprise ontology, or independent organizations.

## 5. Limitations and threats to validity
Both adapters share the same resource and authorization implementation under one host administrator. Distinct local representations and keys are not independently administered organizations. Only a bounded synthetic reservation, approved vocabularies, exact compatibility and controlled faults were tested. Resource owner readback is evidence of a digital booking in its own system, not independent proof of physical pickup. No real money, sales, external payment, general ontology negotiation, revocation or actual process interruption. Decision correctness measures dispositions under designed conditions, not a reliability percentage for the world. Matching a submitted dataset and manifest does not prove physical truth, identity, security, population generalization, or correctness of the underlying study.

## 6. Discussion
The candidate gate evaluates only the registered conditions and metrics. A failed gate is preserved as a research finding, not a reason to suppress the study. Deferrals trade decision coverage for caution. Do not infer a protocol-wide assurance from this outcome.

## 7. Conclusion and next experiment
Decision: passed-under-model. Compare independent operator implementations and real integration burden, typed vocabulary revisions, revocation and actual interruptions, external pickup or service delivery evidence. Adopt existing interoperability profiles if they cover the same function.

## 8. Reproducibility and artifact inventory
Original source license declaration: Original project code Apache-2.0; dependencies under upstream terms. Only synthetic public keys and test tokens; no private credentials.. [Computed metrics](metrics.json). [Input manifest](../../experiments/EXP-043-v1/manifest.json); SHA-256 `7b5a5dcd7eb69dfa94d6463c0723be42ac9224730f99a53939cf43eb57de7c84`.

- [PLAN.md](../../experiments/EXP-043-v1/PLAN.md) · SHA-256 `9fc47b6c7ad6516f3d36a0961ee8b5fef63cd2787aad3dfe5314cbf4737a8364`
- [audit.py](../../experiments/EXP-043-v1/audit.py) · SHA-256 `547fb442bb0d26cb0d4881ba9c53f59b59ddf68b0808f302ee242e2695c6807d`
- [config.json](../../experiments/EXP-043-v1/config.json) · SHA-256 `5d68e07bc933a164e95d14b38577c3a6e006d24a7d8cd84be0e6acc0566f49ae`
- [design-sha256.txt](../../experiments/EXP-043-v1/design-sha256.txt) · SHA-256 `ad991c1a1d8ddd2c7f88b5ce3718eec8b6c698806e4e11c8e894d6b35b7a61b8`
- [fixtures.json](../../experiments/EXP-043-v1/fixtures.json) · SHA-256 `caa5a376129e6bc1c0d2704e3113649dd239bf83b67bf8a8555e7d9b8fc9312a`
- [hardware.json](../../experiments/EXP-043-v1/hardware.json) · SHA-256 `7417beb74c5f9daac4b2e836813e3f6b361ac08710655f41b1f119a25a550115`
- [mapping.txt](../../experiments/EXP-043-v1/mapping.txt) · SHA-256 `a2e84a84b3714d72957935bcebfaea3ef7d839f368c1a26ec751e565c851fe5a`
- [metrics.json](../../experiments/EXP-043-v1/metrics.json) · SHA-256 `a24cebab642fd4f3ad22f797f73339b1fbf08dfd7d4c3da5d0e912a894d57069`
- [record.json](../../experiments/EXP-043-v1/record.json) · SHA-256 `16fc81ed93f8cab37bdcac2a9ef456d5d993e3349e55c8485e1e5a18cb7e648f`
- [requirements.txt](../../experiments/EXP-043-v1/requirements.txt) · SHA-256 `ad68b316920364a3cc6e4b81ceeddefe4b20d58dac629bb06677680a56b45a3e`
- [reservation_resource.py](../../experiments/EXP-043-v1/reservation_resource.py) · SHA-256 `7455252afb8ade60398c52837dd10791e702588e4e5f2426ba5417f5172f6103`
- [results.jsonl](../../experiments/EXP-043-v1/results.jsonl) · SHA-256 `c29b62c923c6b52fd66b992029167fb9b0adc0dc4c9216dc58cd94092ba8bbf1`
- [run.py](../../experiments/EXP-043-v1/run.py) · SHA-256 `c3dd614af5df8ab6b7277c1d92f3cf1c70fa0105ab2c41727931d0dd15942bcb`
- [seller-shape.txt](../../experiments/EXP-043-v1/seller-shape.txt) · SHA-256 `709cec321b5d522c35d505ac9ffc078a7fd8e0d7b578d3472121ef8c6d6ad63a`
- [semantic-reservation-trace.json](../../experiments/EXP-043-v1/semantic-reservation-trace.json) · SHA-256 `b30d698302aee5d0b3230982f1007da1472fca726c16bd24984503a46e451986`
- [semantic_boundary.py](../../experiments/EXP-043-v1/semantic_boundary.py) · SHA-256 `668ccb77cf7de17f0318b46e19d1ec4541480c1684e6c67590438748cfa4c3ca`

## 9. References
1. SHACL Recommendation — https://www.w3.org/TR/shacl/
2. SKOS Reference — https://www.w3.org/TR/skos-reference/
3. Web of Things Thing Description — https://www.w3.org/TR/wot-thing-description11/
4. OWL-S semantic web services — https://www.w3.org/submissions/OWL-S/
5. PostgreSQL range types — https://www.postgresql.org/docs/16/rangetypes.html
6. iCalendar standard — https://www.rfc-editor.org/rfc/rfc5545.html
7. Rich Authorization Requests — https://www.rfc-editor.org/rfc/rfc9396.html
8. JSON Canonicalization Scheme — https://www.rfc-editor.org/rfc/rfc8785.html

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
