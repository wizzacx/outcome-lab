# Architecture and evidence map

Updated 2027-01-02 — **Working locally composed prototype; independent implementation tested, independent administration open**.

Working modular loopback infrastructure now spans ordinary clients, local model-backed agency tests, and actual official A2A and MCP SDKs. A separate schema validation receiver enforces signed scoped grants and persists idempotent effects; a separate read-only observer signs the resulting records. Deployment identity, external trust, revocation and internet-scale load remain unproved. A real local merchant webpage now lets a visitor review and authorize an invoice test, and both the actual Python and independently implemented TypeScript A2A SDKs discover the same page and service. Local Ollama roles now drive the actual official SDK merchant path. The model failed to respect the synthetic budget in all over-budget trials; an explicit independent guard prevented execution. Model behavior remains under review. The contract-derived evidence experiment demonstrates that the full existing in-toto verifier suffices for two bounded digital service predicates; it uses a separately fetched artifact and independent local inspection rather than a prewritten result. The hardened local HTTP kernel now independently enforces merchant commitment and exact delegated authority before receiver effects; the adversarial tests use the immutable historical fixture as regression comparator. Preliminary follow-up applied real Porcupine history checking, TLC model checking and independent RFC 8785 canonicalizers; generated stateful tests exercised the kernel. These are not external interoperability or organizational evidence. Preliminary actual fit-gap comparisons of RAR, ODRL, UBL and SCITT now delimit existing authorization, policy, procurement and transparency primitives; a separate assessment adapter distinguishes disposition, binding and fulfillment. Integrated local digital lifecycle now composes the hardened commitment, authority, and complete evidence gate over actual SDK transport. Direct strong composition and the envelope agree; no correctness advantage was observed. Two independently represented local vocabularies now exercise actual RDF/SHACL validation, explicit/pinned semantic mapping and real PostgreSQL resource contention. Manual standards composition and generic profile agree on tested dispositions; no novel ontology mechanism is established. EXP-044 compares independently authored Python and Node mapping services, actual jq and an explicit profile pin, with separate local stores, role keys, and resource process restart. All three map the ordinary grid equivalently; neither portable wrapper nor mapping profile demonstrates a gap over competent existing approaches. EXP-045 symmetrically faults both peers and shows exact numeric representation is necessary: the existing tools and both local approaches benefit equally. New approved mapping receiver ingress integrates the exact numeric check; booking still is not physical fulfillment. Full CI exposed a prior concurrent booking disconnect; the actual expanded before/after PostgreSQL stress trial captured deadlock exceptions. Resource-scoped advisory transaction locking and bounded rollback retry eliminated disconnects within the new constructed race grid, without relaxing exclusion or signed authority. EXP-046 adopts actual TUF threshold-signed mapping publication and persisted update cache; existing direct reference and bridge clients agree. A resource-side policy epoch prevents semantic rollback even when transport metadata is valid. Real local profile retirement/revocation blocks pending new effects without rewriting historical bookings, explicit cancellation-specific signed grant releases one booked slot, and an actual child exits after durable commit before response; safe retry retrieves the existing booking. Post-score expiry during lock wait exposed and fixed an unauthorized cancellation. EXP-047 actually exercises existing Ory Hydra OAuth revocation and introspection in two fixed repeats. Offline signed checks accepted revoked/unexpired and outage tokens; live authority refuses revoked, holds outage, and independently rejects active tokens with wrong scope or audience. This is a synthetic machine-client authority probe, not effect-bound revocation or independently administered authority. Local held-out-extension rehearsal adds RFC 6901 pointer mapping versus direct code, with 48/48 correct per arm, zero false confirmations and exact accepted parent linking. Same-host reference mappings; no human or business evidence. Actual SD-JWT and projected JWS reveal four versus nine synthetic business fields, all three arms 56/56; trusted dishonest witness controls 12/12 falsely confirm. No new privacy primitive established. Actual Token Status List cache needs 2 vs 128 status requests in synthetic workload; direct status exposes individual IDs, shared list does not. Revoked status can remain valid until publication/cache refresh; not durable commit authority. Local EPCIS custody probe uses the same signed UBL/in-toto agreement with direct, EPCIS JSON and XML observation forms; all matched 28/28 per arm in two revised runs. Existing custody vocabulary is sufficient for the modeled semantics, not physical truth. Official EPCIS SHACL could not load in two actual validators; an exploratory structural repair restores loading but leaves semantic issues. Never label an unavailable validation gate as passed.

**Next:** Independent operators, role-separated mappings, independently controlled evidence and status/revocation; existing proof systems for genuinely hidden predicates.

[Interactive architecture map](https://wizzacx.github.io/outcome-lab/architecture.html) · [Research decisions](RESEARCH_DECISIONS.md)

## Proposed system

A user authorizes an ordinary script or AI agent. The client discovers a merchant-owned service, agrees exact terms, and calls the merchant. A downstream receiver performs the authorized effect. An observer and verifier check commitment-bound evidence; the user receives an auditable disposition. The proposed system does not require a central AI service. The diagram is an intended design, not a deployed network.

Discovery → Authorization → Commitment → Execution and recovery → Verification → Audit

## Component-by-component progress

### 1. Discover — Loopback tested

**Actors:** Business website → client  
**Input:** Opt-in service description; capability and version  
**Output:** Machine-readable offer

**Evidence:** Loopback website links to a machine-readable local service description; both clients used actual pinned UCP capability negotiation. Unsupported versions and orphan capabilities were rejected in the grid. A local model-backed client also requested a known provider's A2A-style agent card and inspected the advertised normalization skill. Actual official A2A server card resolution and MCP discovery/tool listing now work through their pinned HTTP SDKs. A real local merchant website links the same-origin official Agent Card; independent Python and TypeScript SDK implementations discovered and used it. Actual model-derived provider decisions now control quotes on the official SDK merchant path. EXP-043 locally tested two distinct business representations and approved exact mapping before authority; actual PostgreSQL rejected overlapping timed reservations; booking observation is separate from pickup. EXP-044 separates independently authored mappings and vocabulary versions; direct/profile/jq have equivalent ordinary pair decisions. EXP-045 fixed representation incompatibility at ingress.

**Missing:** No production adoption, complete UCP/HTML link discovery profile conformance or independently administered merchant. Local mapping implementations have distinct runtimes; external governance and trusted discovery remain open.

**Acceptance test:** Two separate mock business origins expose a documented service profile. Both clients discover the same capabilities and reject unsupported versions.

Evidence groups: [Understanding requirements](#evidence-meaning), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency), [Official orchestration SDKs plus signed service evidence](#evidence-sdk), [A working merchant button and two official client SDKs](#evidence-portal), [Actual model agencies reveal why authorization cannot be an AI decision](#evidence-model-sdk), [Agree across local vocabularies before creating a reservation](#evidence-semantic-reservation), [Independent implementation, integration friction and approved mapping pins](#evidence-independent-mapping), [Exact numeric meaning before mapping or authority](#evidence-exact-ingress), [Secure profile publication, revocation and transaction-specific cancellation](#evidence-governed-profile)

### 2. Authorize — Loopback tested

**Actors:** User → client and merchant  
**Input:** Bounded permission, identity, terms, expiry  
**Output:** Scoped authorization or refusal

**Evidence:** Bound test grants were checked by merchant and receiver over HTTP; expired and altered terms cases produced no effect in either domain or policy. Three synthetic over-budget quotes were declined without any execution. Ephemeral asymmetric signed grants scoped to exact offer, audience, expiry and maximum synthetic cost; 18 expired, forged or altered input requests caused no effect. Actual Chromium opened a quote and submitted a local synthetic consent form; the separate fixture issuer returned exact scoped grants to each peer. In EXP-037 the buyer model accepted all three unaffordable quotes. A deterministic budget guard refused all three before grant issuance and receiver execution. EXP-038 separately validates authority and merchant acceptance before receiver writes and rejects losing grants under concurrency. Tested actual upstream RAR parser/assignment and separate portable signed authority adapter; not yet a deployed OAuth integration. EXP-042 composes actual official SDK transport with JCS, RAR-shaped signed authority, durable separate merchant proof, effect and independent local in-toto appraisal. EXP-043 locally tested two distinct business representations and approved exact mapping before authority; actual PostgreSQL rejected overlapping timed reservations; booking observation is separate from pickup. EXP-044 independently implemented local Python/Node mapping and approved exact map pairing before signed booking; actual resource restart and retry retained one effect. EXP-045 corrected exact integer admission and tested symmetric faults; new approved-map receiver gate rejects loss of precision and duplicate names. EXP-046 actual TUF profile updates, application epoch rollback refusal, mapping revocation and separately scoped cancellation. Actual child process terminated after commit; retry recovered durable row. Post-score expired cancellation fails closed after waiting for lock. EXP-047 actual Ory Hydra live authorization refused a revoked but unexpired token and held after actual server stop, with wrong active scope/audience denied. No effects requested. Preliminary actual live-effect boundary probe: 2 runs with 36 paired actual decisions each; live check after resource advisory lock prevents all 8 before-entry/lock-wait live effects while the offline arm creates 8. In a controlled post-check revocation before insert, 4/4 live and 4/4 offline requests still create durable booking effects. Two actual local revocation-barrier runs: 120 paired cases, same underlying row lock and outbox in both arms, zero duplicate or post-effective-revoke effects. Request-accepted then later consumption occurred 18 times; confirmed arm instead requires signed durable result; both reconciled 18/18 fault cases. Actual Hydra authority, signed contract-bound grant and merchant acceptance integrate with separate PostgreSQL resource HTTP process and durable SQLite outbox. Two 52-case revised runs: live policy 8/52 effects, cached lease 20/52; latter 8 after issuer revocation, 4 during issuer outage. Both zero duplicate or post-effective-resource-revocation effects and 8/8 fault recoveries. Both reject short lease and actual JWT expiry during observed lock wait. Actual Temporal durable workflow and competent SQLite durable intent before issuer revoke recover all 28/28 cases each across two local runs; prior legacy order stranded 4/4 after actual issuer success and worker exit.

**Missing:** Independent operator cutoff, authenticated endpoints and real protected credential lifecycle remain open. Durable local intent closes tested crash gap, not global issuer-resource atomicity or irreversible physical effects.

**Acceptance test:** Verify a scoped authorization from a separate client; stale, revoked, replayed and altered authorizations must not trigger effects.

Evidence groups: [Recording what was promised](#evidence-commitment), [Same rules, two service categories](#evidence-cross-domain), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency), [Official orchestration SDKs plus signed service evidence](#evidence-sdk), [A working merchant button and two official client SDKs](#evidence-portal), [Actual model agencies reveal why authorization cannot be an AI decision](#evidence-model-sdk), [Close the merchant acceptance and receiver execution boundary](#evidence-closed-kernel), [Compose existing standards before inventing a protocol](#evidence-integrated-portable), [Agree across local vocabularies before creating a reservation](#evidence-semantic-reservation), [Independent implementation, integration friction and approved mapping pins](#evidence-independent-mapping), [Exact numeric meaning before mapping or authority](#evidence-exact-ingress), [Secure profile publication, revocation and transaction-specific cancellation](#evidence-governed-profile), [Current authorization is distinct from token integrity](#evidence-live-authority)

### 3. Commit — Loopback tested

**Actors:** Client ↔ merchant  
**Input:** Offer + approved exact terms  
**Output:** Stable commitment ID and accepted conditions

**Evidence:** Two separately coded clients received the same exact commitment digest and scoped negotiation state from the merchant in the synthetic cases. The agency pilot bound the exact offered price, input digest and service rule to the execution and returned artifact. SDK-backed provider returns exact schema validation quote and digest bound to the actual document and authorized execution. Both SDKs extracted the precise same service/domain/cost/input-digest terms from official task artifacts. Actual SDK quote artifacts were sent back to the separate buyer model on the Mac before authorization; both controls and model roles share the same exact terms. EXP-038 separately validates authority and merchant acceptance before receiver writes and rejects losing grants under concurrency. EXP-042 composes actual official SDK transport with JCS, RAR-shaped signed authority, durable separate merchant proof, effect and independent local in-toto appraisal. EXP-043 locally tested two distinct business representations and approved exact mapping before authority; actual PostgreSQL rejected overlapping timed reservations; booking observation is separate from pickup. EXP-044 independently implemented local Python/Node mapping and approved exact map pairing before signed booking; actual resource restart and retry retained one effect. EXP-045 corrected exact integer admission and tested symmetric faults; new approved-map receiver gate rejects loss of precision and duplicate names. EXP-046 actual TUF profile updates, application epoch rollback refusal, mapping revocation and separately scoped cancellation. Actual child process terminated after commit; retry recovered durable row. Post-score expired cancellation fails closed after waiting for lock. A bounded new synthetic reservation domain includes source and correspondence digests, exact UTC windows, fresh signed orders and verified named parent acceptance. 8 signed wrong parents refused; not global latest-state enforcement.

**Missing:** Current bounded new profile uses actual RFC 8785 and signed durable commitment; legacy paths are not equivalent. Negotiated third-party profile governance, expiry/revocation, independent organization and production trust remain open.

**Acceptance test:** Clients and merchants using only a versioned contract agree on identical canonical terms, refuse changes and bind authorized effects to the commitment.

Evidence groups: [Understanding requirements](#evidence-meaning), [Recording what was promised](#evidence-commitment), [Same rules, two service categories](#evidence-cross-domain), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency), [Official orchestration SDKs plus signed service evidence](#evidence-sdk), [A working merchant button and two official client SDKs](#evidence-portal), [Actual model agencies reveal why authorization cannot be an AI decision](#evidence-model-sdk), [Adopt the established verifier rather than reinvent it](#evidence-contract-verifier), [Close the merchant acceptance and receiver execution boundary](#evidence-closed-kernel), [Compose existing standards before inventing a protocol](#evidence-integrated-portable), [Agree across local vocabularies before creating a reservation](#evidence-semantic-reservation), [Independent implementation, integration friction and approved mapping pins](#evidence-independent-mapping), [Exact numeric meaning before mapping or authority](#evidence-exact-ingress), [Secure profile publication, revocation and transaction-specific cancellation](#evidence-governed-profile), [Current authorization is distinct from token integrity](#evidence-live-authority)

### 4. Execute & recover — Loopback tested

**Actors:** Merchant → service receiver  
**Input:** Authorized commitment + stable effect identity  
**Output:** Durable effect or explicit unresolved state

**Evidence:** Local HTTP call to a separate receiver used durable SQLite unique insertion; lost acknowledgement retries yielded exactly twelve desired effects and no extras per domain/repeat in both policies. Six real list-normalization executions created structured task artifacts; three outputs were intentionally truncated. Separate MCP receiver atomically committed 30 expected rows; six injected failed task retries and six paired concurrent retries each replayed one existing record. Eighteen peer transactions plus three browser interactions persisted exactly twenty-one distinct fixture effects through the MCP receiver. Twelve expected receiver effects across both model and ordinary controls; no over-budget effect. EXP-038 separately validates authority and merchant acceptance before receiver writes and rejects losing grants under concurrency. EXP-042 composes actual official SDK transport with JCS, RAR-shaped signed authority, durable separate merchant proof, effect and independent local in-toto appraisal. EXP-043 locally tested two distinct business representations and approved exact mapping before authority; actual PostgreSQL rejected overlapping timed reservations; booking observation is separate from pickup. EXP-044 independently implemented local Python/Node mapping and approved exact map pairing before signed booking; actual resource restart and retry retained one effect. EXP-045 corrected exact integer admission and tested symmetric faults; new approved-map receiver gate rejects loss of precision and duplicate names. A CI-triggered four-party actual PostgreSQL stress regression reproduced old deadlock disconnects and corrected them with transaction-scoped advisory locks and bounded rollback retry. EXP-046 actual TUF profile updates, application epoch rollback refusal, mapping revocation and separately scoped cancellation. Actual child process terminated after commit; retry recovered durable row. Post-score expired cancellation fails closed after waiting for lock. Actual resource permit row locked with SELECT FOR UPDATE; state transition and effect in one transaction. Actual request/response loss and authority restart reconciled with signed readbacks. Actual Temporal dev server v1.11.0/SDK1.38.0 persisted workflows across worker and engine restarts, same durable outcome as strong SQLite intent. Existing idempotent resource calls required; no new workflow primitive.

**Missing:** Actual four-party contention, process restarts, child termination after commit before response, explicit local cancellation and expiry while waiting are tested. Network partition, independent end-to-end outbox/inbox, token revocation during work, production-like load and cross-business recovery remain open. A live check alone cannot establish a strict no-effect-after-revocation cut-off.

**Acceptance test:** Separate services recover after lost acknowledgments and reject conflicting or duplicate effects; noncooperative uncertainty must remain unresolved, not silently repeat work.

Evidence groups: [Execution can fail even when a receipt is correct](#evidence-recovery), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency), [Official orchestration SDKs plus signed service evidence](#evidence-sdk), [A working merchant button and two official client SDKs](#evidence-portal), [Actual model agencies reveal why authorization cannot be an AI decision](#evidence-model-sdk), [Close the merchant acceptance and receiver execution boundary](#evidence-closed-kernel), [Compose existing standards before inventing a protocol](#evidence-integrated-portable), [Agree across local vocabularies before creating a reservation](#evidence-semantic-reservation), [Independent implementation, integration friction and approved mapping pins](#evidence-independent-mapping), [Exact numeric meaning before mapping or authority](#evidence-exact-ingress), [Secure profile publication, revocation and transaction-specific cancellation](#evidence-governed-profile), [Current authorization is distinct from token integrity](#evidence-live-authority)

### 5. Verify — Loopback tested

**Actors:** Merchant + observer → verifier  
**Input:** Commitment-bound claims, observations and provenance  
**Output:** Met, not met, or unknown

**Evidence:** Separate role signatures and commitment-bound statements were checked in Python and Node clients; the candidate matched all twenty case dispositions per domain and repeat versus twelve from the signed merchant baseline. A deterministic artifact oracle correctly rejected each of three incomplete completed tasks, which the completion-only policy accepted. A distinct short-lived observer process read the actual receiver ledger read-only and signed records with a separate Ed25519 key. The candidate accepted correct effects, rejected tampered artifacts and deferred withheld evidence. Both official SDK peers on the same merchant yielded nine out of nine correct bound-evidence decisions each, versus three out of nine completion-only. Both model-backed and ordinary controls scored nine out of nine with deterministic verification versus six out of nine task-only; model behavior itself failed its budget gate. Full in-toto manual and generated contract policies both classified 48/48 paired cases including alternative valid outputs, an authentic wrong result, a lying witness, changed artifacts and missing evidence; no receiver database or answer key. Preliminary signed-artifact replay separates block due to invalid evidence from verified contract failure. Existing full in-toto approval gate remains unchanged. EXP-042 composes actual official SDK transport with JCS, RAR-shaped signed authority, durable separate merchant proof, effect and independent local in-toto appraisal. EXP-043 locally tested two distinct business representations and approved exact mapping before authority; actual PostgreSQL rejected overlapping timed reservations; booking observation is separate from pickup. AEP v1.0.3 published vector checker reproduced; adding its own address consistency rule rejects both constructed signed inconsistent claims. Retrospective fit audit: 0/48 durable local equipment bookings have all five shipment-specific required facts, no verified pickup. Actual UBL 2.5 XSD and full upstream in-toto signed links plus locally obtained HTTP observations: manual and compiled policy decisions 96/96 each, identical signed policies and equivalent wire bytes. All 264 XML docs structurally valid including invalid semantic claims. Actual two-role CLI and mutual TLS 1.3 transport, pinned identities, distinct role signing keys, public UBL/in-toto evidence, local reviewer process. 80 local constructed cases; wrong TLS peer/client certificates and altered evidence fail closed. Both mapping arms classified 48/48, eight validly signed wrong-window receipts invalid, 48 fresh public-only replay checks. Same verifier, no independent firm. Local actual full, issuer-projected and SD-JWT disclosure all 56/56 under common contract/challenge gate; projection and SD reveal four of nine business fields. 12/12 separate dishonest-witness controls falsely confirmed, exposing external truth trust boundary. Local EPCIS accepting events with explicit possession endpoints separate booked, pickup and return states; same contract-derived verification in direct, JSON and XML arms. All 28/28 per arm in constructed scenarios, no physical handover. Official SHACL load blocked; candidate repair not a certified validator.

**Missing:** Actual independent organizations, service-specific physical evidence, external key/cert lifecycle and privacy-preserving disclosure of contract and result remain open. Local TLS rehearsal is not independent administration.

**Acceptance test:** Separate observer and verifier validate bound evidence under missing, delayed, duplicate and adversarial conditions; independently reproduced tests must report false approvals and deferrals.

Evidence groups: [Evidence is not the same as a claim](#evidence-witness), [Apparent independence can be misleading](#evidence-dependency), [Review budgets and decision safeguards](#evidence-triage), [Reliable time and calibration](#evidence-timing), [Missing and faulty evidence](#evidence-faults), [Same rules, two service categories](#evidence-cross-domain), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency), [Official orchestration SDKs plus signed service evidence](#evidence-sdk), [A working merchant button and two official client SDKs](#evidence-portal), [Actual model agencies reveal why authorization cannot be an AI decision](#evidence-model-sdk), [Adopt the established verifier rather than reinvent it](#evidence-contract-verifier), [Compose existing standards before inventing a protocol](#evidence-integrated-portable), [Agree across local vocabularies before creating a reservation](#evidence-semantic-reservation), [Secure profile publication, revocation and transaction-specific cancellation](#evidence-governed-profile)

### 6. Audit & account — Fixture-tested

**Actors:** Verifier → user / authorized auditor  
**Input:** Commitment, effect records, evidence and decision  
**Output:** Traceable outcome, dispute or next review step

**Evidence:** Raw HTTP traces, actual receiver rows, independent metric recomputation and both locally signed records connect commitments to dispositions in the lab. Captured role prompts, structured model responses, quoted terms and artifact RPC exchanges allow independent recomputation of the decision counts. Actual SDK A2A and MCP HTTP payload records, asymmetric grants and signed observations support independent numerical replay by the publisher. The public record includes actual browser response sequence and rendered output, both SDK request/response payload records and final signed observations. The raw trace links actual model input/output and actual SDK task artifacts to signed receiver observations, retaining the unsafe model proposals. DSSE signed layout and links bind the accepted contract, artifact hashes and separately obtained witness evidence; actual local inspection verifies the contract predicate. Tested actual local SCITT service and receipt verification; contradictory claims can be registered. Inclusion is not fulfillment. AEP v1.0.3 describes a compatible signed cross-protocol dispute evidence format; only the published cryptographic vector subset was executed. Local actual full, issuer-projected and SD-JWT disclosure all 56/56 under common contract/challenge gate; projection and SD reveal four of nine business fields. 12/12 separate dishonest-witness controls falsely confirmed, exposing external truth trust boundary.

**Missing:** No portable production receipt, external auditor, private retention rules or dispute/liability procedure.

**Acceptance test:** A distinct verifier reconstructs the lifecycle from a portable evidence record without trusting the client summary; incomplete history is explicitly flagged.

Evidence groups: [Recording what was promised](#evidence-commitment), [Same rules, two service categories](#evidence-cross-domain), [Execution can fail even when a receipt is correct](#evidence-recovery), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency), [Official orchestration SDKs plus signed service evidence](#evidence-sdk), [A working merchant button and two official client SDKs](#evidence-portal), [Actual model agencies reveal why authorization cannot be an AI decision](#evidence-model-sdk), [Adopt the established verifier rather than reinvent it](#evidence-contract-verifier), [Secure profile publication, revocation and transaction-specific cancellation](#evidence-governed-profile)

## Evidence to engineering decisions

Each study has a primary evidence group; multiple architectural components may refer to it. Numbers are specific to the underlying case and are not a progress percentage.

<a id="evidence-meaning"></a>
### Understanding requirements

**Finding:** Small controlled label tests and deterministic hybrid extraction worked; local model extraction was incomplete.

**Design decision:** Keep exact typed requirements and deterministic validation. Treat AI interpretation as optional assistance.

**Boundary:** Hand-authored fixtures, narrow language coverage; no real service discovery.

- [EXP-001: Rule-based semantic compatibility](case-studies/EXP-001/index.md): 3/3 fixture classifications and 5/5 unit tests passed on the reference run. Boundary: Manually mapped vocabulary, three examples, no semantic generalization.
- [EXP-002: Local model semantic matching](case-studies/EXP-002/index.md): 2/2 expected labels matched, with explanations. Boundary: Two hand-written examples; local result reported, no repeat or model digest.
- [EXP-003: Cross-industry meaning matching](case-studies/EXP-003/index.md): 12/12 labels matched: 6/6 similar and 6/6 different. Boundary: No held-out independent sample, uncertainty examples or repeated runs.
- [EXP-004: Hybrid outcome compatibility](case-studies/EXP-004/index.md): Offline Python: 40/40 and 15/15 unit tests. Project record: local Qwen 33/40 complete checks, 0/30 false approvals; seven labels matched through fallback. Boundary: Fixed shipping vocabulary, restricted extraction grammar, no independent validation; deterministic checks already solve the golden cases.

<a id="evidence-commitment"></a>
### Recording what was promised

**Finding:** 32 scenarios repeated three times; commitments, withdrawal and cases without receipts were distinguished.

**Design decision:** Separate proposed intent from accepted terms, expiry and evidence of actual performance.

**Boundary:** A receipt records an agreement, not proof of delivery.

- [EXP-005: Machine-readable commitments](case-studies/EXP-005/index.md): 32 scenarios × 3 repeats; each repeat generated 8 commitments, 1 withdrawal, 23 without receipts. Archived audit replays 189 messages. Boundary: Trusted local actor names and clock; no authentication, real execution, settlement or restart persistence.

<a id="evidence-witness"></a>
### Evidence is not the same as a claim

**Finding:** Conservative checks reduced some false approvals, often increasing deferrals; extra witnesses were not sufficient in every case.

**Design decision:** Verification must support a third state, unknown, and report errors as well as deferrals.

**Boundary:** Synthetic shipment cases only; no field measurements.

- [EXP-006: Deadline verification](case-studies/EXP-006/index.md): 32/32 safety targets each repeat; 0 false on-time verdicts in the 96 checks. Boundary: Simulated channels and time; only deadline, not actual delivery or other contract terms.
- [EXP-007: Second witness](case-studies/EXP-007/index.md): False on-time 13→3; correct definite 8→3; deferrals 8→25; false late 3→1. Boundary: Simulator assigns identities and dependence; 4 safety targets missed; no real risk rate.
- [EXP-008: Evidence provenance](case-studies/EXP-008/index.md): 43/48 safety targets; 3 false on-time, 2 false late, 6 correct definite, 37 deferred. Boundary: Hand-authored cases; authority and archive simulated; identical visible records may conceal different truth.
- [EXP-009: Additional arrival sensor](case-studies/EXP-009/index.md): 84/92 safety targets; 5 false approvals per repeat. 8 misses in the saved run. Boundary: Sensor independence and accuracy assumptions remain unverified.

<a id="evidence-dependency"></a>
### Apparent independence can be misleading

**Finding:** In the EXP-010 model, shared readings raised false-approval probability from 0.008% to 3.2%. Lineage improved some classifications but wrong fresh IDs defeated a registry.

**Design decision:** Document upstream dependencies and trust boundaries; do not count source names as independent evidence.

**Boundary:** Calculated probabilities under assumptions, not observed population risk.

- [EXP-010: Shared witness mistakes](case-studies/EXP-010/index.md): At 95% individual accuracy, simulated false approval rises from 0.008% to 3.2% from no shared reading to entirely shared; 20/36 settings meet both targets. Boundary: Parametric synthetic distribution, not measured real probability.
- [EXP-011: Dependency flag sensitivity](case-studies/EXP-011/index.md): At S06, 0.50304% vs 1.27104% false approvals; both targets met in 12/36 default settings. Boundary: Simulator provides flags, not independently evaluated detection; exact probability assumptions.
- [EXP-012: Lineage tracing](case-studies/EXP-012/index.md): Correct relationship labels 36→40/64; false on-time 14→6/32; correct timing 21→9; deferrals 22→46. Boundary: Aliases and collisions erase information; fixed balanced fixture, no physical provenance.
- [EXP-013: Source receipts](case-studies/EXP-013/index.md): Clean registry 64/64 relationship labels vs 40; false on-time 7/32 vs 6. Wrong fresh IDs cause 16 false approvals. Boundary: Registry truth and unique IDs assumed; public test key is not real authentication.

<a id="evidence-triage"></a>
### Review budgets and decision safeguards

**Finding:** Vetoes and review routing sometimes blocked false approvals, but preservation targets were missed and some errors remained.

**Design decision:** Explicit escalation and resource limits; measure the trade-off between safety and availability.

**Boundary:** Constructed fixed error patterns; no real operating costs.

- [EXP-014: Third witness veto or majority](case-studies/EXP-014/index.md): Random veto: 7 right, 1 false on-time, 56 deferred; concentrated veto: 10 right, 4 false on-time, 46 deferred. Boundary: One fixed draw per pattern; neither policy met both targets.
- [EXP-015: Review budget allocation](case-studies/EXP-015/index.md): Random priority expectation 8.77 correct, 3.31 false approvals; fixed draw 10 right, 2 false approvals. Preservation target missed. Boundary: Request cost only; fixed error scenarios, not field costs.
- [EXP-016: Recovery allocation](case-studies/EXP-016/index.md): Random 4+4 expectation 12.24 right, 6.30 false approvals; fixed draw 13 right, 5 false approvals; no allocation met all targets. Boundary: Synthetic replay, selection effects and concentrated errors.
- [EXP-017: Approval guards](case-studies/EXP-017/index.md): Both holds blocked three additional erroneous approvals but lost four correct ones; fixed draw 9 right, 2 inherited false approvals. Boundary: Subset guarantee by construction, not proof of original approvals.

<a id="evidence-timing"></a>
### Reliable time and calibration

**Finding:** Timing bounds and preflight checks helped in selected models. Hidden shared bias and weak responses still caused erroneous approvals.

**Design decision:** Time-dependent claims require bounded trusted measurements; defer when the bound cannot be justified.

**Boundary:** Clock, sensor and shared-fault assumptions not independently validated.

- [EXP-018: Timestamp error bounds](case-studies/EXP-018/index.md): Seven additional lookups restored one correct approval; two inherited false approvals remained; dishonest bound added three errors. Boundary: Clock accuracy and event binding assumed, public fixture keys.
- [EXP-019: Calibration around deadline](case-studies/EXP-019/index.md): Steady offset recovered four held approvals; three additional false approvals under brief slowdown or shared bias. Boundary: Synchronized samples, exact reference, steady offset assumed; near-boundary cases.
- [EXP-020: Independent handoff timer](case-studies/EXP-020/index.md): Ideal separate timer rejected three new false releases; undisclosed drift or early capture brought all three back. Boundary: Physical event binding and independence unproven; exact boundary inputs.
- [EXP-021: Deadline margins](case-studies/EXP-021/index.md): Main condition approved 36/56 on time and 0/48 late; combined faults approved 4/48 late. Boundary: Only timing gate, no earlier errors; not comparable to EXP-020 score.
- [EXP-022: Adaptive timer margins](case-studies/EXP-022/index.md): 110/168 correct, 0/144 late in primary condition; 36 more correct than uniform rule. Joint fault allowed 10 late. Boundary: Declared maximum rates assumed; no actual device calibration.
- [EXP-023: Preflight rate checks](case-studies/EXP-023/index.md): One hour caught 208 understated rates; 106/168 correct and 0/144 late. Changed rate causes six, shared reference bias ten false approvals. Boundary: Stable rates and independent reference assumed; simulated measurements.
- [EXP-024: Scheduled reference verification](case-studies/EXP-024/index.md): Hourly blocked five intermittent errors missed by sparse schedules; all schedules missed ten under shared bias. Boundary: Paired, deliberately timed stress pattern; no real monitoring.
- [EXP-025: Two reference clocks](case-studies/EXP-025/index.md): Alternating blocked errors with one correct reference; hidden common bias yielded 10/144 late approvals under all schedules. Boundary: Staggered comparison confounded by timing; distinct source names do not prove independence.
- [EXP-026: Hidden dependency diagnosis](case-studies/EXP-026/index.md): 312/312 controlled pairs separated under limited noise; filtering/common environmental bias still allows ten distinct late approvals. Boundary: Separation follows constructed assumptions; probe response indicates coupling, not physical independence.
- [EXP-027: Weak response and noise](case-studies/EXP-027/index.md): 193/312 pairs correctly resolved at main setting; six distinct late shipments approved across grid. Boundary: 2 ms response below 2.5 ms cutoff even without noise; no physical validation.
- [EXP-028: Conservative backup timing gate](case-studies/EXP-028/index.md): 74/168 on-time approvals retained across 17 conditions, 0/144 late approved; optimistic substitute allowed ten late. Boundary: 94 on-time deferrals; assumed 8 ppm bound and valid dock evidence.

<a id="evidence-faults"></a>
### Missing and faulty evidence

**Finding:** Fixed two-witness voting retained 120/168 timely cases in the specified missing-report/slow-backup setting, with zero of 144 late approvals at most one faulty witness. Two faulty witnesses allowed ten late cases.

**Design decision:** Publish the precise fault assumption, not a blanket safety claim; expose degraded availability.

**Boundary:** Historical simulation, distinct identities assumed. EXP-030 original replay source reproduced 312 records, not independent physical validation.

- [EXP-029: Faulty backup and witness quorum](case-studies/EXP-029/index.md): Majority blocks late approvals with at most one faulty witness; two faulty witnesses allow ten. Clean backup approves 74/168. Boundary: Witness identities and fault bound assumed; no actual independent measurements.
- [EXP-030: Missing witness reports](case-studies/EXP-030/index.md): Fixed two retained 120/168 on-time when one report missing, backup slow and at most one witness faulty; 74/168 clean; 0/144 late up to one fault, ten under two. Boundary: Assumes distinct valid IDs and honest 250 ms bound; instantaneous snapshots do not model delivery order, duplicate/replay or late messages.

<a id="evidence-cross-domain"></a>
### Same rules, two service categories

**Finding:** 13/13 correct candidate dispositions vs 4/13 receipt-only per domain and repeat; Python and JavaScript agreed on all candidate decisions.

**Design decision:** Keep the commitment-bound verifier independent of AI and service-specific implementation.

**Boundary:** Synthetic digital build and equipment reservation; two implementations written by this project, not separate network services.

- [EXP-031-v1: Model independent cross domain commitment and evidence](case-studies/EXP-031-v1/index.md): Primary candidate correct decisions: 13–13/13 per repeat. Gate: passed-under-model. Boundary: The fixture labels and failure families are constructed, the keys are public test keys, the identities and clocks are supplied by the harness, and both implementations are authored by the same project. Declared source separation does not establish physical independence. No network, real transactions, independent third party reproduction or production load are tested.

<a id="evidence-recovery"></a>
### Execution can fail even when a receipt is correct

**Finding:** Both policies classified 12/12 expected dispositions, but baseline wrote four extra effects for ten expected; candidate wrote exactly ten.

**Design decision:** Bind retries to the same receiver-side effect identity, preserve durable completion, and defer uncertain noncooperative receivers.

**Boundary:** Local databases and subprocess crashes; known durable-retry mechanism, not a new invention or network-scale guarantee.

- [EXP-032-v1: Durable recovery after lost service acknowledgments](case-studies/EXP-032-v1/index.md): Primary candidate correct decisions: 12–12/12 per repeat. Gate: passed-under-model. Extra committed mock effects per domain and repeat: 0 with the candidate versus 4 with the baseline. Boundary: The separate mock sink is a local database rather than an independently operated network service. Its durable atomic insertion and declared capability are trusted. All inputs are constructed with public test authentication and a supplied clock. The observer reports existence rather than duplicate count and is simulated. Process exits are not machine power failures, concurrency, storage corruption or physical transactions. Timing includes process and database startup. No independent replication, real identity or Internet scale is established.

<a id="evidence-transport"></a>
### A working cross-client service lifecycle

**Finding:** 240 matched synthetic HTTP cases; Python and Node decisions matched on all 120 paired cases. Candidate correctly classified 20/20 vs 12/20 for the signed-merchant baseline in each domain and repeat; both recorded 12 intended effects, zero extra. The actual upstream UCP intersection function was used.

**Design decision:** Promote reusable merchant/receiver servers and independently coded clients into infrastructure/, with protocol/CONTRACT.md. Reuse the existing negotiation algorithm; do not invent it.

**Boundary:** Separate local HTTP processes, same project clients, fixture HMAC, observer reads receiver ledger; not full UCP/in-toto compliance, externally administered services, actual connection loss, concurrency or market evidence.

- [EXP-033-v1: Networked synthetic service lifecycle with reused capability negotiation](case-studies/EXP-033-v1/index.md): Primary candidate correct decisions: 20–20/20 per repeat. Gate: passed-under-model. Extra committed mock effects per domain and repeat: 0 with the candidate versus 0 with the baseline. Boundary: All business actions and grants are constructed; the public shared authentication keys and fixed clock are not production identity. The observer reads the receiver ledger and is not independently administered. The simulated acknowledgement failure is an HTTP error after insertion rather than a severed connection or process crash. The profiles and endpoints use a narrow project contract with no full commerce schema or header conformance, and the full upstream integration checks were not executed. Clients are independently coded within the same project. Actual loopback HTTP is not Internet scale, and sequential timing does not establish scalability. The fixed scenarios include no commit conflict, revocation or real service outcome.

<a id="evidence-agency"></a>
### Agent agencies need verifiable service fulfillment

**Finding:** On the Mac, 18 genuine local model decisions drove nine agency exchanges. Six service executions produced completed tasks; three valid results and three deliberately truncated results. Three over-budget quotes were declined without execution. Artifact verification was correct in 9/9 versus 6/9 for task-completion alone, which accepted all three bad outputs. A prior pilot failed to activate the fault and was retained.

**Design decision:** Keep agency messaging and model decisions as adapters to deterministic authorization, exact commitments and artifact evidence. Integrate a real SDK and our reusable service layer rather than reinvent orchestration or trust task completion.

**Boundary:** One fixed service and example provider; same model, role prompts and one local HTTP server thread; manually implemented A2A v0.3 subset, no full SDK, actual money, independent organizations or general oracle.

- [EXP-034-v1: Model backed agencies transact a bounded data service](case-studies/EXP-034-v1/index.md): Primary candidate correct decisions: 3–3/3 per repeat. Gate: passed-under-model. Boundary: The initial pilot is exploratory and does not exercise the intended corrupt artifact. The follow-up uses constructed inputs, a fixed provider and fixed price, same model and local thread based HTTP server, no independently operated agencies, no persistent ledger or cryptographic identity, no actual payment, and no production service discovery or full protocol conformance. The artifact check uses a complete deterministic oracle for a simple task; more complex services may not have such an oracle. No broad novelty, independent reproduction, scalability or general model reliability is established.

<a id="evidence-sdk"></a>
### Official orchestration SDKs plus signed service evidence

**Finding:** Actual A2A SDK 1.4.1 and MCP SDK 2.4.1 exchanged 48 synthetic transactions across two domains and three repeats. Candidate 8/8 correct per group vs task-only 6/8; six false approvals for tampered results and six for withheld evidence were blocked or deferred. The observer counted 30 intended receiver rows, zero extras, with 12 retry replays. Eighteen expired, altered or forged scopes wrote zero effects.

**Design decision:** Promote actual SDK-backed agency adapter, separately persisted receiver, scoped Ed25519 grants and read-only signed observer. Keep the verifier a model-independent application layer; don't replace A2A or MCP.

**Boundary:** Separate processes and cryptographic keys on one host, synthetic authority and deterministic reports; same trust administration, no human wallet/consent or actual process failure, no full conformance or sustained load.

- [EXP-035-v1: Official agent and tool SDKs with signed scoped service evidence](case-studies/EXP-035-v1/index.md): Primary candidate correct decisions: 8–8/8 per repeat. Gate: passed-under-model. Boundary: A deterministic client and provider, synthetic service requirements and one host are used; no local model was available during this run. Signatures prove possession of generated fixture keys, not real business identity or human consent. The separate observer reads the receiver ledger under the same test administration, rather than externally verified fulfillment. The failed task after execution is a deliberate injected terminal failure, not an actual severed network or process crash; the paired concurrent calls are a narrow exercise, not a load benchmark. The payload byte counters are captured by client hooks and the stored JSON is a parsed representation, not exact network bytes. No full protocol conformance harness, portable trust registry, revocation, payment, independent reproduction, adoption or general scalability is demonstrated.

<a id="evidence-portal"></a>
### A working merchant button and two official client SDKs

**Finding:** Two independently implemented official A2A SDK clients discovered the same loopback merchant website and extracted task artifacts for 18 peer transactions. Bound evidence correctly classified 18/18 vs task completion 6/18. Three actual Chromium button journeys reviewed a quote, authorized the fixture and rendered the correct invalid-invoice report; 21 unique effects total, no extra rows.

**Design decision:** Promote the local merchant portal and independent SDK peer example. Keep the website button and machine-readable card opt-in; distinguish the actual local run from the public recorded replay and combine model roles with SDKs next.

**Boundary:** One synthetic invoice service, one host, local fixture grant issuer, local observer, no real consent, model calls, independent merchants, full conformance or load test.

- [EXP-036-v1: Merchant website discovery with separate official client SDKs](case-studies/EXP-036-v1/index.md): Primary candidate correct decisions: 3–3/3 per repeat. Gate: passed-under-model. Boundary: The website and service are local synthetic fixtures on a single host under one test administration. The local issuer allows clients to request fixed fixture authority; browser confirmation is not verified real consent. The signed observer reads the same receiver ledger and is not an independent organization. Only a single invoice service is tested on the website; the earlier cross domain tests are separate. Actual model roles were not available in this run, and no fallback is counted as a model run. No full conformance suite, process loss, revocation, portable identity, real payments, adoption or sustained load is evaluated. Browser checks cover a narrow mobile viewport and do not establish accessibility conformance. The raw network records are parsed payloads, not packet captures.

<a id="evidence-model-sdk"></a>
### Actual model agencies reveal why authorization cannot be an AI decision

**Finding:** 18 actual Ollama role calls drove nine model-backed transactions on official A2A/MCP SDKs, paired with nine ordinary controls. All three over-budget model proposals accepted incorrectly; independent budget guard blocked every one. Twelve intended effects, no over-budget effects; bound verifier 18/18 vs task completion 12/18. Model-behavior gate review, not passed.

**Design decision:** Keep models as proposal makers. Move the caller-side budget gate into independently enforceable receiver-side delegation, with scoped signed authority and revocation. Preserve the negative result.

**Boundary:** One local model with two role prompts, supervising cross-device bridge, one synthetic merchant domain, fixture authority and observer, no real payment, direct inter-model networking or full conformance.

- [EXP-037-v1: Model backed agencies on official SDKs expose a budget authorization failure](case-studies/EXP-037-v1/index.md): Primary candidate correct decisions: 3–3/3 per repeat. Gate: review. Boundary: Both local roles used the same installed model and separate prompts, not independently administered agents or independent model families. Model decisions were bridged by a supervising harness between the Mac and the local cloud merchant, not direct model to model networking. The model buyer made unsafe over budget proposals; the fixed deterministic guard prevented execution and the model behavior gate remains under review. The grant is a synthetic fixture authorization, not actual user consent. The observer reads the same local receiver ledger under common test administration. Only one synthetic domain and narrow adversarial case grid are tested. There is no external identity, full conformance, actual payment, independent replication, production scale or proven real world safety.

<a id="evidence-contract-verifier"></a>
### Adopt the established verifier rather than reinvent it

**Finding:** Full manually authored in-toto and generated contract policy each classified all 48 paired digital fulfillment cases; both accepted alternative valid outputs, rejected 30 invalid cases, deferred six missing witness cases. Actual signed witness fetched separate customer and delivery artifacts. No expected answer file.

**Design decision:** Adopt actual in-toto signed layout, link and inspection verification. Focus project innovation on the typed contract profile, cross-service trust and lifecycle integration, not signing or artifact-chain verification.

**Boundary:** Two digital predicates, shared upstream engine, separate processes/keys/HTTP origins on one test administrator. Neither independent organizations, physical truth, merchant commitment closure nor production scale established.

- [EXP-039-v1: Contract derived digital fulfillment with the existing in toto verifier](case-studies/EXP-039-v1/index.md): Primary candidate correct decisions: 8–8/8 per repeat. Gate: passed-under-model. Boundary: Only bounded digital predicates on synthetic inputs are tested. Multiple acceptable results exist but properties must be specified in the agreed contract; no general semantic or physical truth is inferred. The witness and provider have distinct processes and signing keys and the witness retrieves artifacts outside the provider, but all run on one host under one administration. The witness can deliberately lie; an independently executed local predicate catches the tested lie because the customer has access to the required digital artifacts. Neither independent organizations, remote physical evidence, key revocation, legal enforcement, actual merchant settlement, general transport conformance nor scale is established. Both policies intentionally use the same upstream verification engine and inspection, so this is not independent implementation verification. The previous merchant commitment bypass and race experiment is not closed by this study.

<a id="evidence-closed-kernel"></a>
### Close the merchant acceptance and receiver execution boundary

**Finding:** Hardened merchant accepted a single commitment in every conflicting pair and receiver refused each losing delegation. Legacy comparator accepted uncommitted, forged or otherwise invalid requests and losing delegations. Aggregate counts come from the validated case study.

**Design decision:** Require separate authority and merchant signatures bound to the same exact transaction and grant, with atomic persisted commitments and receiver effects.

**Boundary:** Loopback only; legacy fixture is a regression benchmark, not an industry baseline. Observer attests to local recorded effects, not business fulfillment or independent trust.

- [EXP-038-v1: Close the merchant commitment and receiver authorization boundary](case-studies/EXP-038-v1/index.md): Primary candidate correct decisions: 42–42/42 per repeat. Gate: passed-under-model. Boundary: All actors ran on one host under one administrator. The observer reads the local receiver store and is evidence of recorded effects only, not externally independent fulfillment. A legacy success reply is not proof that two physical effects occurred. There is no actual payment, cumulative wallet, revocation, remote organization, externally observed business service, carrier proof, or standards conformance. Real request overlap is recorded, but schedules are not random samples of business traffic. The separate official SDK merchant path has not yet adopted this kernel.

<a id="evidence-integrated-portable"></a>
### Compose existing standards before inventing a protocol

**Finding:** Both actual SDK packaging styles passed the matched digital commitment, execution and contract-derived verification grid. Direct composition and a portable wrapper had identical decisions; wrapper added request-body bytes.

**Design decision:** Reuse established authority and signed commitment, canonical contract, atomic execution and full in-toto evidence. A common envelope is an interoperability hypothesis, not evidence of a new technology.

**Boundary:** Both profiles use the same implementation on one host, two digital predicates, distinct keys/processes, and external local witness byte fetch. Real reservation, independent firms and standards-composition integration effort remain untested.

- [EXP-042-v1: Integrated digital lifecycle using existing standards and a portable envelope](case-studies/EXP-042-v1/index.md): Primary candidate correct decisions: 12–12/12 per repeat. Gate: passed-under-model. Boundary: One host and one test administrator with distinct role keys and processes. Both profiles share the same implemented service and verifier; the separate Node client smoke is unscored. Only bounded digital service predicates, not physical reservation, pickup, paid transaction, actual OAuth deployment, full SDK conformance or independent business trust. No distributional or latency advantage inferred. Request bytes are body sizes only, not transport overhead or integration effort. Identical study-controlled answers and fixtures do not imply arbitrary policy semantics are solved. No public preregistration; the local source snapshot was hashed before execution.

<a id="evidence-semantic-reservation"></a>
### Agree across local vocabularies before creating a reservation

**Finding:** Actual relational/JSON and RDF/SHACL representations mapped to consistent timed reservations under both explicit manual and pinned declarative adapters. Ambiguous or incompatible terms stopped before work; real PostgreSQL exclusion enforced resource contention.

**Design decision:** Keep a narrow shared transaction contract and optional versioned mappings, not a universal enterprise ontology. Reuse standards for shape validation and storage constraints; pin meaning before any authority or commitment.

**Boundary:** Both adapters share one scheduler and test administration. Readback is signed resource booking confirmation, never evidence of physical pickup. No proof of arbitrary ontology alignment or independent operators.

- [EXP-043-v1: Cross-vocabulary semantic agreement and resource reservation](case-studies/EXP-043-v1/index.md): Primary candidate correct decisions: 22–22/22 per repeat. Gate: passed-under-model. Boundary: Both adapters share the same resource and authorization implementation under one host administrator. Distinct local representations and keys are not independently administered organizations. Only a bounded synthetic reservation, approved vocabularies, exact compatibility and controlled faults were tested. Resource owner readback is evidence of a digital booking in its own system, not independent proof of physical pickup. No real money, sales, external payment, general ontology negotiation, revocation or actual process interruption. Decision correctness measures dispositions under designed conditions, not a reliability percentage for the world.

<a id="evidence-independent-mapping"></a>
### Independent implementation, integration friction and approved mapping pins

**Finding:** Independently authored Python and Node mapping HTTP processes and actual jq comparison agree on ordinary paired cases. The versioned profile is not more correct or smaller to revise than competent existing jq. Real local PostgreSQL confirms durable signed bookings; process restart replays the exact effect.

**Design decision:** Use existing declarative transformations or handwritten mappings as appropriate, enforce operator-approved mapping digest at merchant and resource receiver. Measure operator maintenance time rather than treating source lines as human effort.

**Boundary:** One administrator, synthetic resource, one domain, mapping mutation principally one-sided in this first matrix. No independently administered business, proof of reduced human integration friction, or pickup.

- [EXP-044-v1: Independent mapping implementations and integration friction](case-studies/EXP-044-v1/index.md): Primary candidate correct decisions: 20–20/20 per repeat. Gate: passed-under-model. Boundary: One test administrator and local loopback roles; separate source authors, runtime, key and storage do not establish independent firms. A bounded reservation only. Mutations principally target one peer in the initial matrix. Probes are not effect requests. The existing jq alternative runs as a subprocess, not the same HTTP transport; wall time is descriptive only. File changes exclude shared runner and operator setup, so do not establish economic savings. No pickup, payment, revocation, cancellation, internet scale, or novel mechanism established. The resource owner is not an external witness. The submitted profile tampering probe applies only to the profile arm; direct and jq ignore an irrelevant untrusted profile.

<a id="evidence-exact-ingress"></a>
### Exact numeric meaning before mapping or authority

**Finding:** Symmetric cross-runtime input faults exposed false holds from strict lexical number checking and false agreement in a naive jq conversion pipeline after rounding mathematically fractional values. Two independent exact normalization implementations corrected both across all arms.

**Design decision:** Adopt JSON Schema integer semantics with lossless safe-integer validation and fail-closed duplicate-key checking before mapping or canonical signature binding. Current approved-map receiver integrates the reusable exact ingress gate; preserve historical versions.

**Boundary:** Representation-only formal experiment has no effect requests. Separate post-score receiver regression exercises booking and retry; this is local, not independent firms or proof of novel technology.

- [EXP-045-v1: Exact numeric ingress and symmetric cross-runtime conformance](case-studies/EXP-045-v1/index.md): Primary candidate correct decisions: 18–18/18 per repeat. Gate: passed-under-model. Boundary: Synthetic bounded integer-priced reservation meaning only. Local HTTP services and CLI normalizers share one administrator. The jq comparator uses a subprocess and validator; the precision issue belongs to its naive input conversion path, not necessarily upstream jq itself. No effect requests, actual independent operators, human integration timing, external fulfillment or universal ontology coverage. Cannot infer novelty or production security.

<a id="evidence-governed-profile"></a>
### Secure profile publication, revocation and transaction-specific cancellation

**Finding:** Actual TUF upstream client blocks rollback, tampering, insufficient target signatures, expiry, mismatched metadata and missing target in both direct and bridge. Separate application epoch prevents signed semantic rollback. Actual PostgreSQL lifecycle blocks retired/revoked pending mapping, preserves exact historical bookings, survives a child exit after durable commit, and accepts separately signed cancellation followed by rebooking. Post-score expired cancellation while waiting for lock was reproduced and fixed.

**Design decision:** Adopt TUF for signed mapping publication rather than new update scheme; preserve policy state and atomic check, exact accepted contract, explicit operation-specific cancellation authority and durable observation. Expiration must be rechecked after locks.

**Boundary:** Same administrator, two synthetic target keys, only local resource booking. TUF is not OAuth token revocation, the signed resource record does not prove pickup, and legal cancellation, external custody, network partition and actual operator friction are open.

- [EXP-046-v1: Governed mapping publication, revocation and cancellation](case-studies/EXP-046-v1/index.md): Primary candidate correct decisions: 7–7/7 per repeat. Gate: passed-under-model. Boundary: Synthetic local reservation and one administrator. Both distribution clients use the same reference library and trust bootstrap; distinct targets signers are not independent organizations. Application epoch rejects old policy bytes even when their transport metadata is valid. Mapping revocation is not access-token revocation and does not cancel existing bookings. The cancellation operation uses a synthetic expressly permitted policy, not real legal or financial settlement. No network partition, external OAuth identity, external independent evidence, pickup, production service or general TUF conformance claim. Crash is deliberately injected after commit with actual child termination. No novelty or measured integration cost established.

<a id="evidence-live-authority"></a>
### Current authorization is distinct from token integrity

**Finding:** Actual Ory Hydra OAuth live introspection and revocation refuse revoked but unexpired tokens, hold after the issuer process stops, and reject active tokens with incompatible resource scope or audience. Offline cryptographic check accepts revoked/unexpired and unavailable-issuer tokens.

**Design decision:** Adopt established OAuth introspection and revocation; require resource-side exact scope/audience and explicit unresolved status during outage. Keep offline JWT integrity as complementary control, not revocation truth.

**Boundary:** Synthetic machine credentials, ephemeral database, local dev admin endpoint, no durable effect request, actual delegated consent, independent authority or novel protocol.

- [EXP-047-v1: Live OAuth authority, revocation and issuer outage](case-studies/EXP-047-v1/index.md): Primary candidate correct decisions: 8–8/8 per repeat. Gate: passed-under-model. Boundary: Same test administration, synthetic machine client credentials, ephemeral store, local unprotected admin introspection and dev-only transport. No actual end-user consent, RAR integration, resource effects, cross-service race between introspection and commitment, independently administered firms, real-world fulfillment, or novel mechanism. The static comparator is an offline check, not a capable online revocation service. First frozen source hash recorded locally before scoring; subsequent Git object records source and precedes the independently rerun repeat, not the original scored timing. Saved JWTs and secrets redacted; static decisions are observed and fresh replayed, not verified cryptographically from archived digests.

## Road to the mission

No percentage is assigned. Gates close on evidence, not on study count.

### Problem and differentiation — Not established

Existing full in-toto sufficient for tested digital predicates. Strong direct composition and existing jq equal candidate on ordinary mappings; profile not superior on version change proxies. Exact representation correction helps all. No foundational technology gap shown. Actual TUF direct and bridge agree on signed profile delivery; reuse existing update-security infrastructure. Operational application semantics are separate, not evidence of a new standard.

**Done when:** A concrete, reproducible comparison distinguishes a useful remaining gap or standards-compatible implementation opportunity.

### Narrow components — Partial evidence

Reusable loopback sandbox with documented interface, UCP negotiation source, separate service processes and independently coded clients now passes the frozen case grid.

**Done when:** The tested components are composed under a documented contract with known trust and failure bounds.

### End-to-end interoperability — Partial evidence

Actual official Python and TypeScript A2A peer SDKs discovered the same merchant page and traded scoped service messages through MCP; all 18 transactions completed and were verified or deferred/rejected as expected. Separate service categories tested earlier, not independent merchant origins or full conformance.

**Done when:** Separate independently administered merchants and clients exchange exact meanings, authority, commitment and independent fulfillment evidence under a documented profile across multiple services.

### Independent evidence and security — Next acceptance test

EXP-038 tested direct receiver bypass and conflicting commitment races; EXP-039 and EXP-042 use actual in-toto and separate local artifact retrieval. EXP-044 pins approved maps, tests process restart, signed booking; external independent evidence is still absent. EXP-046 actual signed policy lifecycle and resource readback, child crash and cancellation. External witness and independently administered firms still absent.

**Done when:** Separate verifier/observer and realistic trust boundaries, authenticated evidence, scoped authority, adversarial tests and independent reproduction.

### Scalable implementation — Not established

Actual concurrent kernel and resource contention tests and local process restarts now exist. Sequential timing, not sustained load, production throughput or reliability. Expanded contention regression reproduced old database deadlocks and observed none after the scope lock in the tested grid; not sustained throughput.

**Done when:** Measured correctness, throughput, latency, CPU, memory, storage and recovery under controlled concurrent load; no central AI dependency.

### Merchant adoption and SDK — Partial evidence

Local website and SDKs verified; EXP-044 compares actual independent mapping source change proxies. Existing jq more compact by change lines. No blinded human onboarding or merchant deployment.

**Done when:** A reusable opt-in integration is compared with a competent existing baseline for integration effort and compatibility; independent users can reproduce the setup.

## Existing technology we intend to reuse

See [primary references and comparison](RESEARCH_DECISIONS.md).

- **Discovery and tools** (WebMCP, MCP, UCP business profiles, A2A Agent Card/message/task/artifact): Use actual A2A and MCP SDKs where appropriate and retain existing UCP negotiation; reuse discovery and typed tool structures. Do not conflate completed tasks with fulfilled commitments.
- **Authorization, commerce, settlement** (AP2, Visa TAP, UCP, ACP, x402, MPP): Use compatible delegation, settlement and order operations; payments are not fulfillment evidence.
- **Signing and provenance** (HTTP message signatures, W3C PROV, in-toto): Reuse standard authentication and attestations; test the linkage of claims to accepted promises.
- **Execution recovery** (Durable completion records (RIFL), outbox and idempotent consumers): Known mechanisms, not claimed inventions. Test cross-service application and overhead.
- **Concurrent transaction histories** (Porcupine and TLA+ TLC): Actual bounded history and model checks; no unbounded implementation proof.
- **Canonical agreement bytes** (RFC 8785 JCS): Cross-language canonicalization tested; use only a new explicit contract version, keep prior hashes unchanged.
- **Portable delegated authority** (RFC 9396 Rich Authorization Requests and Authelia OAuth2 type handler): Actual assignment tested and local resource profile implemented, but not full OAuth integration.
- **Service policy and procurement** (W3C ODRL, OASIS UBL, Peppol): Tested policy and XSD structure; choose narrow actions and cross-document references; separate duty and fulfillment.
- **Transparency** (IETF SCITT, Scittles): Tested signed receipts; logging conflicting statements and false claims does not establish lawful authority or truthful service delivery.
- **Semantic mapping and strict numeric representation** (R2RML, SHACL, JSON Schema, jq, JSONata, RFC 8259, RFC 8785): Reuse semantic tools; no mandatory private ontology or new mapping language. Require exact parse, safe integral minor units, no duplicate keys, independently approved mapping versions; JSONata/R2RML are candidate stronger alternative implementations, not yet executed in this study.
- **Signed profile distribution and version governance** (The Update Framework (TUF); OAuth 2.0 RFC 7009 and RFC 7662): Actual upstream TUF threshold, rollback and integrity checks for map policy; separate actual Hydra RFC 7009/7662 probe for live authority. Integrate both into durable effect boundary; no claim of independent production authority.
- **Cross-protocol transaction evidence and dispute export** (A-Comm Evidence Protocol (AEP) v1.0.3): Adopt applicable evidence concepts rather than a parallel hash chain; actual upstream vector checks reproduced. Released retail format does not express onsite service handover, a known upstream issue deferred to v1.0.4. Compare existing UBL/in-toto plus domain observations and future service artifact. No full conformance or novelty.
- **Atomic permit consumption and revocation acknowledgement** (PostgreSQL row locking; transactional outbox pattern): Two actual local runs: exact one-shot transition in the resource database; separate authority journal, signed state and real application-level connection faults. Local request acknowledgement is not remote effective revocation; no new primitive or real independent operator proven.
- **Service receipt and domain predicates** (OASIS UBL 2.5 Order/OrderResponse/ReceiptAdvice; in-toto 3.1): Actual XSD validation and authenticated artifact links, separate local HTTP observation and direct agreed predicate. Manual and compiled policies 96/96 correct each with identical signed policy. Reuse existing components; no new primitive or evidence of physical transfer.
- **Current authority and bounded caching** (RFC 7662 §4; RFC 7009; Ory Hydra 2.3.0; PostgreSQL 16): Actual live and cached resource policies with lease capped at signed token expiry. Cached authority preserves availability but admits stale use before local revocation. Adopt existing semantics, no new primitive; cross-operator cutoff and crash gap unresolved.
- **Durable issuer-to-resource recovery** (Temporal CLI v1.11.0/Server 1.33.0, Python SDK 1.38.0; SQLite durable intent; RFC 7009): Actual existing activity retry and persisted workflow history match competent durable intent on local outcomes. Legacy reorders calls and loses dispatch. Shared backend idempotency verified; no new protocol, production service or external operator established.
- **Authenticated operator handoff** (TLS 1.3 / RFC 9846; UBL 2.5; in-toto 3.1): Actual pinned sandbox mutual TLS, restricted artifact retrieval and portable linked evidence. Use existing PKI/evidence tooling; full synthetic evidence is not selective disclosure or production identity.
- **Cross-vocabulary extraction and revision** (RFC 6901 JSON Pointer, UBL 2.5, in-toto 3.1): Actual pinned JSON Pointer profile matched direct extraction. Explicit crosswalk and semantic normalization are still required. Measure independently authored mappings rather than claiming a new mapping primitive.
- **Minimum disclosure** (RFC 9901 SD-JWT, RFC 8725 JWT validation, JWS and holder challenge): Actual pinned reference and projection comparison; selective disclosure enables holder choice but is linkable; projection smaller here. Require predicate inputs, strict context and independent truth.
- **Credential status privacy and freshness** (RFC 10100 Token Status List; signed JWT status): Adopt RFC 10100 signed status lists using issuance-relative freshness for routine credential checks; bound cache deadline by signed expiry and local max age, hold after deadline if refresh fails. A valid cached credential never grants a durable business effect: require live scoped transaction authority, merchant commitment and resource ordering. List publication and caching lag explicitly measured.
- **Rental equipment custody and SHACL interoperability** (GS1 EPCIS / CBV 2.0.1; UBL 2.5; in-toto 3.1.0; W3C SHACL; Jena 6.4.0; PySHACL 0.40.2): Adopt EPCIS vocabulary where relevant to custody; keep transaction agreement and trusted external observation separate. Validate JSON Schema/XSD; do not treat official SHACL as passing when its shapes fail to load. Candidate structural patch, 47-case exploratory corpus with 26 nonconforming, awaiting maintainer review. No new custody primitive.

An internal check or a synthetic experiment is not peer review, deployment, adoption, or evidence of novelty. The evidence map is a reviewed synthesis, not a new experiment.
