# Study-wide coverage and acceptance map

One opt-in business button, any compatible client, independently accountable transaction evidence, no mandatory AI provider or private ontology.

Never replace evidence from an earlier experiment. Fixture studies remain historical; controls tested in later studies supersede their evidentiary strength, not their archived bytes. Formal reports link immutable manifests; preliminary designs remain labeled separately.

**Inventory:** 30 frozen historical reports; 15 versioned evidence bundles; 14 supplemental design directories. These counts are not a progress score.

| Scope | Status | Evidence groups | Next acceptance test |
|---|---|---|---|
| Can any compatible software find a participating merchant and discover versioned offers? | bounded-local | EXP-001, EXP-002, EXP-003, EXP-004, EXP-033-v1, EXP-035-v1, EXP-036-v1, EXP-046-v1 | Real independently governed HTTPS origins; standard discovery relation, capability negotiation changes, unsupported versions and malicious endpoint metadata. |
| Can different internal vocabularies agree on exact transaction meaning? | bounded-local | EXP-001, EXP-002, EXP-003, EXP-004, EXP-031-v1, EXP-043-v1, EXP-044-v1, EXP-045-v1, EXP-046-v1, held-out-vocab, epcis-custody | Independent operators author vocabularies and approve mappings; nonlinear unit/currency conversions, changing policy and multi-domain contract compatibility. |
| Does authority bind user, business, action, price, expiration and terms? | bounded-local | EXP-005, EXP-037-v1, EXP-038-v1, EXP-042-v1, EXP-043-v1, EXP-044-v1, EXP-046-v1, EXP-047-v1, EXP-041-v1, live-effect-boundary, revocation-barrier, authority-effect-integration, durable-revocation-workflow, token-status-list | Independent authority and merchant/resource operators agree cutoff; test authenticated endpoints, issuer-to-outbox crash interval and actual irreversible effects. Cached lease is not immediate revoke. |
| Can either side bypass or change signed merchant acceptance or mapping? | bounded-local | EXP-038-v1, EXP-042-v1, EXP-043-v1, EXP-044-v1, EXP-046-v1, EXP-047-v1, EXP-040-v1, live-effect-boundary, revocation-barrier, authority-effect-integration, held-out-vocab | Signed version distribution, stale or revoked mapping approval and independent merchant key administration; transaction commitment remains bound to old accepted exact version. |
| Can conflicting, repeated and interrupted effects remain safe? | bounded-local | EXP-029, EXP-030, EXP-032-v1, EXP-038-v1, EXP-043-v1, EXP-044-v1, EXP-046-v1, EXP-047-v1, EXP-040-v1, live-effect-boundary, revocation-barrier, authority-effect-integration, durable-revocation-workflow | Independent authenticated services, secure credential retrieval, non-cooperative/permanent failure, sustained workloads and dispute recovery. |
| Is the promised work actually verified rather than merely completed? | bounded-local | EXP-006, EXP-007, EXP-008, EXP-009, EXP-010, EXP-011, EXP-012, EXP-013, EXP-014, EXP-015, EXP-016, EXP-017, EXP-018, EXP-019, EXP-020, EXP-021, EXP-022, EXP-023, EXP-024, EXP-025, EXP-026, EXP-027, EXP-028, EXP-039-v1, EXP-042-v1, EXP-043-v1, EXP-041-v1, aep-fit-gap, service-evidence, operator-handoff, held-out-vocab, selective-evidence, epcis-custody | Independent businesses supply actual digital and physical evidence, compare strong existing stack and forthcoming AEP service format; local token transfer is not physical pickup. |
| Can ordinary software and different AI providers use the same transaction controls? | bounded-local | EXP-034-v1, EXP-035-v1, EXP-036-v1, EXP-037-v1, EXP-042-v1, agency-pilot | Independent non-AI implementations and different models/providers, no model-specific privilege or hidden prewritten answer key. |
| Does this architecture reduce integration and maintenance work beyond current standards? | not-demonstrated | EXP-042-v1, EXP-043-v1, EXP-044-v1, EXP-045-v1, EXP-041-v1, aep-fit-gap, service-evidence, operator-handoff, held-out-vocab, selective-evidence, epcis-custody | Measure actual consenting independent operators’ active and elapsed integration/revision work with role-separated C/D task packets, same evidence gate, counterbalanced arms, errors and assists. No local correctness gap. |
| Can independently administered businesses transact without common custody? | open | EXP-036-v1, EXP-044-v1, EXP-041-v1, durable-revocation-workflow, operator-handoff, held-out-vocab | Consenting independent operators run the self-serve handoff on separately controlled machines, authenticate public fingerprints independently, then exchange actual service evidence. |
| Can commerce records, cancellation, settlement and dispute reconcile safely? | open | EXP-005, EXP-042-v1, EXP-046-v1, EXP-041-v1 | Local synthetic explicit cancellation releases the slot. Actual UBL/Peppol rule validation, procurement references, real settlement/refunds/disputes and lawful contracts; payment does not imply fulfillment. |
| Can parties validate evidence without disclosing unnecessary private data? | open | EXP-006, EXP-007, EXP-008, EXP-009, EXP-010, EXP-011, EXP-012, EXP-013, EXP-014, EXP-015, EXP-016, EXP-017, EXP-039-v1, EXP-046-v1, EXP-041-v1, aep-fit-gap, operator-handoff, selective-evidence, token-status-list | Independent observation and shared trust policy; status/revocation and durable nonce lifecycle, and existing proofs for necessary hidden predicates. Projection and SD-JWT both minimize tested plaintext; neither ensures witness truth. |
| Does performance hold at realistic scale without a central AI service? | open | EXP-018, EXP-019, EXP-020, EXP-021, EXP-022, EXP-023, EXP-024, EXP-025, EXP-026, EXP-027, EXP-028, EXP-033-v1, EXP-038-v1, EXP-043-v1, EXP-040-v1, token-status-list | Measured throughput and p50/p95/p99, CPU/memory/storage, contention, multi-host partitions and resource constraints; avoid population inference from synthetic grid. |

## Runnable test registry

### Can any compatible software find a participating merchant and discover versioned offers?

- [research-design/EXP-036-v1/run.py](research-design/EXP-036-v1/run.py)
- [tests/test_portal_evidence.py](tests/test_portal_evidence.py)
- [research-design/EXP-046-v1/run.py](research-design/EXP-046-v1/run.py)

### Can different internal vocabularies agree on exact transaction meaning?

- [research-design/EXP-043-v1/run.py](research-design/EXP-043-v1/run.py)
- [research-design/EXP-044-v1/run.py](research-design/EXP-044-v1/run.py)
- [research-design/EXP-045-v1/run.py](research-design/EXP-045-v1/run.py)
- [research-design/EXP-046-v1/run.py](research-design/EXP-046-v1/run.py)
- [research-design/held-out-vocab/run.py](research-design/held-out-vocab/run.py)
- [research-design/held-out-vocab/audit.py](research-design/held-out-vocab/audit.py)
- [research-design/epcis-custody/run.py](research-design/epcis-custody/run.py)
- [research-design/epcis-custody/audit.py](research-design/epcis-custody/audit.py)
- [research-design/epcis-custody/structural_repair.py](research-design/epcis-custody/structural_repair.py)

### Does authority bind user, business, action, price, expiration and terms?

- [research-design/EXP-038-v1/run.py](research-design/EXP-038-v1/run.py)
- [research-design/EXP-042-v1/run.py](research-design/EXP-042-v1/run.py)
- [research-design/EXP-044-v1/run.py](research-design/EXP-044-v1/run.py)
- [research-design/EXP-046-v1/run.py](research-design/EXP-046-v1/run.py)
- [research-design/EXP-047-v1/run.py](research-design/EXP-047-v1/run.py)
- [research-design/live-effect-boundary/run.py](research-design/live-effect-boundary/run.py)
- [research-design/live-effect-boundary/audit.py](research-design/live-effect-boundary/audit.py)
- [research-design/revocation-barrier/run.py](research-design/revocation-barrier/run.py)
- [research-design/revocation-barrier/audit.py](research-design/revocation-barrier/audit.py)
- [research-design/authority-effect-integration/run.py](research-design/authority-effect-integration/run.py)
- [research-design/authority-effect-integration/audit.py](research-design/authority-effect-integration/audit.py)
- [research-design/durable-revocation-workflow/run.py](research-design/durable-revocation-workflow/run.py)
- [research-design/durable-revocation-workflow/audit.py](research-design/durable-revocation-workflow/audit.py)
- [research-design/token-status-list/run.mjs](research-design/token-status-list/run.mjs)
- [research-design/token-status-list/audit.mjs](research-design/token-status-list/audit.mjs)

### Can either side bypass or change signed merchant acceptance or mapping?

- [research-design/EXP-038-v1/run.py](research-design/EXP-038-v1/run.py)
- [research-design/EXP-043-v1/run.py](research-design/EXP-043-v1/run.py)
- [research-design/EXP-044-v1/run.py](research-design/EXP-044-v1/run.py)
- [research-design/EXP-046-v1/run.py](research-design/EXP-046-v1/run.py)
- [research-design/EXP-047-v1/run.py](research-design/EXP-047-v1/run.py)
- [research-design/live-effect-boundary/run.py](research-design/live-effect-boundary/run.py)
- [research-design/live-effect-boundary/audit.py](research-design/live-effect-boundary/audit.py)
- [research-design/revocation-barrier/run.py](research-design/revocation-barrier/run.py)
- [research-design/revocation-barrier/audit.py](research-design/revocation-barrier/audit.py)
- [research-design/authority-effect-integration/run.py](research-design/authority-effect-integration/run.py)
- [research-design/authority-effect-integration/audit.py](research-design/authority-effect-integration/audit.py)
- [research-design/held-out-vocab/run.py](research-design/held-out-vocab/run.py)
- [research-design/held-out-vocab/audit.py](research-design/held-out-vocab/audit.py)

### Can conflicting, repeated and interrupted effects remain safe?

- [research-design/EXP-038-v1/run.py](research-design/EXP-038-v1/run.py)
- [research-design/EXP-043-v1/run.py](research-design/EXP-043-v1/run.py)
- [research-design/EXP-044-v1/run.py](research-design/EXP-044-v1/run.py)
- [tools/reservation_contention_regression.py](tools/reservation_contention_regression.py)
- [research-design/EXP-046-v1/run.py](research-design/EXP-046-v1/run.py)
- [tools/cancellation_expiry_regression.py](tools/cancellation_expiry_regression.py)
- [research-design/EXP-047-v1/run.py](research-design/EXP-047-v1/run.py)
- [research-design/live-effect-boundary/run.py](research-design/live-effect-boundary/run.py)
- [research-design/live-effect-boundary/audit.py](research-design/live-effect-boundary/audit.py)
- [research-design/revocation-barrier/run.py](research-design/revocation-barrier/run.py)
- [research-design/revocation-barrier/audit.py](research-design/revocation-barrier/audit.py)
- [research-design/authority-effect-integration/run.py](research-design/authority-effect-integration/run.py)
- [research-design/authority-effect-integration/audit.py](research-design/authority-effect-integration/audit.py)
- [research-design/durable-revocation-workflow/run.py](research-design/durable-revocation-workflow/run.py)
- [research-design/durable-revocation-workflow/audit.py](research-design/durable-revocation-workflow/audit.py)

### Is the promised work actually verified rather than merely completed?

- [research-design/EXP-039-v1/run.py](research-design/EXP-039-v1/run.py)
- [research-design/EXP-042-v1/run.py](research-design/EXP-042-v1/run.py)
- [research-design/EXP-043-v1/run.py](research-design/EXP-043-v1/run.py)
- [research-design/aep-fit-gap/run.py](research-design/aep-fit-gap/run.py)
- [research-design/aep-fit-gap/fit.py](research-design/aep-fit-gap/fit.py)
- [research-design/service-evidence/run.py](research-design/service-evidence/run.py)
- [research-design/service-evidence/audit.py](research-design/service-evidence/audit.py)
- [research-design/operator-handoff/run.py](research-design/operator-handoff/run.py)
- [research-design/operator-handoff/audit.py](research-design/operator-handoff/audit.py)
- [research-design/held-out-vocab/run.py](research-design/held-out-vocab/run.py)
- [research-design/held-out-vocab/audit.py](research-design/held-out-vocab/audit.py)
- [research-design/selective-evidence/run.py](research-design/selective-evidence/run.py)
- [research-design/selective-evidence/postscore.py](research-design/selective-evidence/postscore.py)
- [research-design/epcis-custody/run.py](research-design/epcis-custody/run.py)
- [research-design/epcis-custody/audit.py](research-design/epcis-custody/audit.py)
- [research-design/epcis-custody/structural_repair.py](research-design/epcis-custody/structural_repair.py)

### Can ordinary software and different AI providers use the same transaction controls?

- [research-design/EXP-036-v1/run.py](research-design/EXP-036-v1/run.py)
- [research-design/EXP-037-v1/run.py](research-design/EXP-037-v1/run.py)
- [research-design/EXP-042-v1/run.py](research-design/EXP-042-v1/run.py)

### Does this architecture reduce integration and maintenance work beyond current standards?

- [research-design/EXP-044-v1/run.py](research-design/EXP-044-v1/run.py)
- [research-design/EXP-045-v1/run.py](research-design/EXP-045-v1/run.py)
- [research-design/aep-fit-gap/run.py](research-design/aep-fit-gap/run.py)
- [research-design/aep-fit-gap/fit.py](research-design/aep-fit-gap/fit.py)
- [research-design/service-evidence/run.py](research-design/service-evidence/run.py)
- [research-design/service-evidence/audit.py](research-design/service-evidence/audit.py)
- [research-design/operator-handoff/run.py](research-design/operator-handoff/run.py)
- [research-design/operator-handoff/audit.py](research-design/operator-handoff/audit.py)
- [research-design/held-out-vocab/run.py](research-design/held-out-vocab/run.py)
- [research-design/held-out-vocab/audit.py](research-design/held-out-vocab/audit.py)
- [research-design/selective-evidence/run.py](research-design/selective-evidence/run.py)
- [research-design/selective-evidence/postscore.py](research-design/selective-evidence/postscore.py)
- [research-design/epcis-custody/run.py](research-design/epcis-custody/run.py)
- [research-design/epcis-custody/audit.py](research-design/epcis-custody/audit.py)
- [research-design/epcis-custody/structural_repair.py](research-design/epcis-custody/structural_repair.py)

### Can independently administered businesses transact without common custody?

- [research-design/EXP-044-v1/OPERATOR-TRIAL.md](research-design/EXP-044-v1/OPERATOR-TRIAL.md)
- [research-design/durable-revocation-workflow/run.py](research-design/durable-revocation-workflow/run.py)
- [research-design/durable-revocation-workflow/audit.py](research-design/durable-revocation-workflow/audit.py)
- [research-design/operator-handoff/run.py](research-design/operator-handoff/run.py)
- [research-design/operator-handoff/audit.py](research-design/operator-handoff/audit.py)
- [research-design/held-out-vocab/run.py](research-design/held-out-vocab/run.py)
- [research-design/held-out-vocab/audit.py](research-design/held-out-vocab/audit.py)

### Can commerce records, cancellation, settlement and dispute reconcile safely?

- [research-design/EXP-041-v1/README.md](research-design/EXP-041-v1/README.md)
- [research-design/EXP-046-v1/run.py](research-design/EXP-046-v1/run.py)

### Can parties validate evidence without disclosing unnecessary private data?

- [tools/author.py](tools/author.py)
- [tools/knowledge.py](tools/knowledge.py)
- [research-design/EXP-039-v1/run.py](research-design/EXP-039-v1/run.py)
- [research-design/EXP-046-v1/run.py](research-design/EXP-046-v1/run.py)
- [research-design/aep-fit-gap/run.py](research-design/aep-fit-gap/run.py)
- [research-design/aep-fit-gap/fit.py](research-design/aep-fit-gap/fit.py)
- [research-design/operator-handoff/run.py](research-design/operator-handoff/run.py)
- [research-design/operator-handoff/audit.py](research-design/operator-handoff/audit.py)
- [research-design/selective-evidence/run.py](research-design/selective-evidence/run.py)
- [research-design/selective-evidence/postscore.py](research-design/selective-evidence/postscore.py)
- [research-design/token-status-list/run.mjs](research-design/token-status-list/run.mjs)
- [research-design/token-status-list/audit.mjs](research-design/token-status-list/audit.mjs)

### Does performance hold at realistic scale without a central AI service?

- [research-design/EXP-038-v1/run.py](research-design/EXP-038-v1/run.py)
- [research-design/EXP-043-v1/run.py](research-design/EXP-043-v1/run.py)
- [research-design/token-status-list/run.mjs](research-design/token-status-list/run.mjs)
- [research-design/token-status-list/audit.mjs](research-design/token-status-list/audit.mjs)

## Supplemental records (not formal claims)

- [EXP-040-v1](research-design/EXP-040-v1): Actual Porcupine histories, finite TLC model, RFC 8785 cross-runtime canonicalization and Hypothesis stateful checks; preliminary.
- [EXP-041-v1](research-design/EXP-041-v1): Actual standards fit-gap probes of RAR, ODRL, UBL and SCITT; operator trial kit, preliminary.
- [agency-pilot](research-design/agency-pilot): Historical local model agency development kit, not an independent business trial.
- [aep-fit-gap](research-design/aep-fit-gap): Actual pinned AEP v1.0.3 published vector checks, paired cryptographic/consistency probe, and retrospective reservation-format fit audit; no full AEP conformance.
- [live-effect-boundary](research-design/live-effect-boundary): Two actual local Hydra/PostgreSQL runs with exact signed grant and merchant commitment; live check avoids pre-check revoked effects but not the after-check/before-write race.
- [revocation-barrier](research-design/revocation-barrier): Actual separated authority SQLite outbox and PostgreSQL permit transaction, signed resource confirmation, interrupted HTTP and authority restart. 120 local measured cases.
- [service-evidence](research-design/service-evidence): Actual official UBL 2.5 XSD, separate HTTP witness and upstream in-toto 3.1; 96 paired revised cases, identical manual and compiled signed policy, no independent operators.
- [authority-effect-integration](research-design/authority-effect-integration): Actual Hydra machine authority, separate merchant/resource/authority processes, local permit and outbox, two 52-case revised runs live vs bounded cached lease; no independent operators.
- [durable-revocation-workflow](research-design/durable-revocation-workflow): Actual Temporal 1.11.0 dev server, SDK 1.38.0, compared with durable SQLite intent before first issuer call. 28/28 each across two local runs, 4/4 legacy unrecovered. Independent operator trial design; no external enrollment.
- [operator-handoff](research-design/operator-handoff): Actual mutual TLS 1.3, pinned role identities, UBL/in-toto CLI and public portable evidence; two fresh 40-case local rehearsals, no independent operators enrolled.
- [held-out-vocab](research-design/held-out-vocab): Actual RFC 6901 pointer implementation vs direct Python mapping, same real UBL/in-toto/mTLS evidence and parent-linked revisions. 48/48 each, 48 fresh public reappraisals, no human or independent firm. Operator task packet scaffolding separately smoke-tested.
- [selective-evidence](research-design/selective-evidence): Actual pinned SD-JWT reference vs full and projected JWS, three arms 56/56 each, 168 public reappraisals; 12/12 separate dishonest trusted-witness controls falsely confirmed. Synthetic records only.
- [token-status-list](research-design/token-status-list): Actual @owf/token-status-list 0.12.0 signed list and HTTP APIs, direct online vs live list vs two TTL policies: 128 matrix and 1024 workload decisions, privacy/request tradeoff and stale allowed status distinguished; no actual transaction.
- [epcis-custody](research-design/epcis-custody): Two revised local 42-decision runs: direct/JSON/XML custody evidence match 28/28 per arm, paired fixture; official SHACL load defect reproduced in two engines, candidate structural correction loads but 26/47 corpus results fail semantic validation. No actual handover, human integration measurement or upstream acceptance.
