# Architecture and evidence map

Updated 2026-12-30 — **Working loopback prototype**.

Reusable loopback merchant/receiver infrastructure now works with two ordinary clients and a separate local model-backed agency pilot. The agencies discovered a provider and negotiated a quote through an A2A-style exchange, executed a real data service, and verified the artifact against accepted terms. Production identity, SDK conformance, independently operated services and load remain unproved.

**Next:** Integrate official A2A SDK and MCP tool gateway with the existing durable service lifecycle; add authenticated delegation, independent observer trust, interruption and concurrent retry tests.

[Interactive architecture map](https://wizzacx.github.io/outcome-lab/architecture.html) · [Research decisions](RESEARCH_DECISIONS.md)

## Proposed system

A user authorizes an ordinary script or AI agent. The client discovers a merchant-owned service, agrees exact terms, and calls the merchant. A downstream receiver performs the authorized effect. An observer and verifier check commitment-bound evidence; the user receives an auditable disposition. The proposed system does not require a central AI service. The diagram is an intended design, not a deployed network.

Discovery → Authorization → Commitment → Execution and recovery → Verification → Audit

## Component-by-component progress

### 1. Discover — Loopback tested

**Actors:** Business website → client  
**Input:** Opt-in service description; capability and version  
**Output:** Machine-readable offer

**Evidence:** Loopback website links to a machine-readable local service description; both clients used actual pinned UCP capability negotiation. Unsupported versions and orphan capabilities were rejected in the grid. A local model-backed client also requested a known provider's A2A-style agent card and inspected the advertised normalization skill.

**Missing:** No real participating websites or complete UCP profile/header conformance; the prototype uses a request body and reserved example capabilities.

**Acceptance test:** Two separate mock business origins expose a documented service profile. Both clients discover the same capabilities and reject unsupported versions.

Evidence groups: [Understanding requirements](#evidence-meaning), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency)

### 2. Authorize — Loopback tested

**Actors:** User → client and merchant  
**Input:** Bounded permission, identity, terms, expiry  
**Output:** Scoped authorization or refusal

**Evidence:** Bound test grants were checked by merchant and receiver over HTTP; expired and altered terms cases produced no effect in either domain or policy. Three synthetic over-budget quotes were declined without any execution.

**Missing:** Public fixture HMAC and fixed clock are not real identity, revocation, delegation or trusted user consent.

**Acceptance test:** Verify a scoped authorization from a separate client; stale, revoked, replayed and altered authorizations must not trigger effects.

Evidence groups: [Recording what was promised](#evidence-commitment), [Same rules, two service categories](#evidence-cross-domain), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency)

### 3. Commit — Loopback tested

**Actors:** Client ↔ merchant  
**Input:** Offer + approved exact terms  
**Output:** Stable commitment ID and accepted conditions

**Evidence:** Two separately coded clients received the same exact commitment digest and scoped negotiation state from the merchant in the synthetic cases. The agency pilot bound the exact offered price, input digest and service rule to the execution and returned artifact.

**Missing:** No production canonical form, independent organization, general contract language, or negotiated third-party profile.

**Acceptance test:** Clients and merchants using only a versioned contract agree on identical canonical terms, refuse changes and bind authorized effects to the commitment.

Evidence groups: [Understanding requirements](#evidence-meaning), [Recording what was promised](#evidence-commitment), [Same rules, two service categories](#evidence-cross-domain), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency)

### 4. Execute & recover — Loopback tested

**Actors:** Merchant → service receiver  
**Input:** Authorized commitment + stable effect identity  
**Output:** Durable effect or explicit unresolved state

**Evidence:** Local HTTP call to a separate receiver used durable SQLite unique insertion; lost acknowledgement retries yielded exactly twelve desired effects and no extras per domain/repeat in both policies. Six real list-normalization executions created structured task artifacts; three outputs were intentionally truncated.

**Missing:** Injected HTTP error not real dropped connection; no concurrent or machine failure test and no noncooperative service guarantee.

**Acceptance test:** Separate services recover after lost acknowledgments and reject conflicting or duplicate effects; noncooperative uncertainty must remain unresolved, not silently repeat work.

Evidence groups: [Execution can fail even when a receipt is correct](#evidence-recovery), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency)

### 5. Verify — Loopback tested

**Actors:** Merchant + observer → verifier  
**Input:** Commitment-bound claims, observations and provenance  
**Output:** Met, not met, or unknown

**Evidence:** Separate role signatures and commitment-bound statements were checked in Python and Node clients; the candidate matched all twenty case dispositions per domain and repeat versus twelve from the signed merchant baseline. A deterministic artifact oracle correctly rejected each of three incomplete completed tasks, which the completion-only policy accepted.

**Missing:** Observer is on receiver process; fixture keys and supplied clock do not demonstrate organizational or physical independence. No full attestation conformance.

**Acceptance test:** Separate observer and verifier validate bound evidence under missing, delayed, duplicate and adversarial conditions; independently reproduced tests must report false approvals and deferrals.

Evidence groups: [Evidence is not the same as a claim](#evidence-witness), [Apparent independence can be misleading](#evidence-dependency), [Review budgets and decision safeguards](#evidence-triage), [Reliable time and calibration](#evidence-timing), [Missing and faulty evidence](#evidence-faults), [Same rules, two service categories](#evidence-cross-domain), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency)

### 6. Audit & account — Fixture-tested

**Actors:** Verifier → user / authorized auditor  
**Input:** Commitment, effect records, evidence and decision  
**Output:** Traceable outcome, dispute or next review step

**Evidence:** Raw HTTP traces, actual receiver rows, independent metric recomputation and both locally signed records connect commitments to dispositions in the lab. Captured role prompts, structured model responses, quoted terms and artifact RPC exchanges allow independent recomputation of the decision counts.

**Missing:** No portable production receipt, external auditor, private retention rules or dispute/liability procedure.

**Acceptance test:** A distinct verifier reconstructs the lifecycle from a portable evidence record without trusting the client summary; incomplete history is explicitly flagged.

Evidence groups: [Recording what was promised](#evidence-commitment), [Same rules, two service categories](#evidence-cross-domain), [Execution can fail even when a receipt is correct](#evidence-recovery), [A working cross-client service lifecycle](#evidence-transport), [Agent agencies need verifiable service fulfillment](#evidence-agency)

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

## Road to the mission

No percentage is assigned. Gates close on evidence, not on study count.

### Problem and differentiation — Not established

Prior-art matrix exists. The benefit over capable UCP/ACP, provenance and transactional recovery approaches is not established.

**Done when:** A concrete, reproducible comparison distinguishes a useful remaining gap or standards-compatible implementation opportunity.

### Narrow components — Partial evidence

Reusable loopback sandbox with documented interface, UCP negotiation source, separate service processes and independently coded clients now passes the frozen case grid.

**Done when:** The tested components are composed under a documented contract with known trust and failure bounds.

### End-to-end interoperability — Partial evidence

Actual loopback HTTP exchange and 120/120 Python/Node decision-pair agreement; no independent third-party client, ratified full transport conformance or deployed merchant.

**Done when:** Two separate clients and two mock merchants exchange identical semantics using a versioned contract; all negative cases are measured.

### Independent evidence and security — Next acceptance test

Role-distinct signed claims and observer records over loopback; receiver observer and public fixture keys are not independent trust administration.

**Done when:** Separate verifier/observer and realistic trust boundaries, authenticated evidence, scoped authority, adversarial tests and independent reproduction.

### Scalable implementation — Not established

Measured sequential loopback request timings and payload sizes, but no concurrency or throughput evidence.

**Done when:** Measured correctness, throughput, latency, CPU, memory, storage and recovery under controlled concurrent load; no central AI dependency.

### Merchant adoption and SDK — Not established

Working documented local reference sandbox; no merchant SDK installation or real adoption.

**Done when:** A reusable opt-in integration is compared with a competent existing baseline for integration effort and compatibility; independent users can reproduce the setup.

## Existing technology we intend to reuse

See [primary references and comparison](RESEARCH_DECISIONS.md).

- **Discovery and tools** (WebMCP, MCP, UCP business profiles, A2A Agent Card/message/task/artifact): Reuse discovery, typed tool and agency messaging contracts; use official SDK where feasible and do not conflate a completed task with a fulfilled commitment.
- **Authorization, commerce, settlement** (AP2, Visa TAP, UCP, ACP, x402, MPP): Use compatible delegation, settlement and order operations; payments are not fulfillment evidence.
- **Signing and provenance** (HTTP message signatures, W3C PROV, in-toto): Reuse standard authentication and attestations; test the linkage of claims to accepted promises.
- **Execution recovery** (Durable completion records (RIFL), outbox and idempotent consumers): Known mechanisms, not claimed inventions. Test cross-service application and overhead.

An internal check or a synthetic experiment is not peer review, deployment, adoption, or evidence of novelty. The evidence map is a reviewed synthesis, not a new experiment.
