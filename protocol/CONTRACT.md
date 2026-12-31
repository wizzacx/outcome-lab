# Outcome Commons local service profile — draft 0.1

**Experimental, loopback only. No UCP or in-toto conformance claim.** This is a minimal executable interface using the upstream UCP negotiation function and the in-toto Statement v1 shape. It does not define a new public well-known URI or registered capability. Names and predicate URI use reserved example domains. Do not use the bundled public test keys for real services.

## Actors and transport

- Merchant process: local website and JSON service profile on `127.0.0.1`, independent SQLite commitment ledger.
- Receiver process: separate local HTTP server and durable SQLite effect ledger, plus observer endpoint reading these effects. This is a distinct process, not a third-party organization or proof of independent physical observation.
- Client: ordinary independently coded Python or JavaScript app. No model, cloud identity, real purchase, payments or credentials.
- Test authority: harness creates public-fixture-key HMAC-scoped authorization; discovery never grants authority.

| Operation | Input | Output |
| --- | --- | --- |
| GET / | none | HTML with read-only link to /profile |
| GET /profile | none | UCP-shaped version and capability map, domain |
| POST /negotiate | client profile | selected capability/version set, or unsupported version |
| POST /commit | transaction, exact terms, scope grant and client profile | immutable terms digest, negotiated capabilities |
| POST /execute | transaction, exact digest and same grant | signed merchant Statement or explicit failure |
| POST /perform (receiver) | transaction, stable effect id, terms digest, grant | atomic effect record or refusal |
| POST /observe (receiver) | transaction and synthetic failure mode | separately signed observation or missing evidence |

Existing UCP intersection semantics: mutually declared names and highest shared version, orphan extensions removed. Code is vendored unmodified at a pinned commit. Deviations: profile is carried in the request body, not fetched through UCP-Agent; no general UCP schema generation/validation, no UCP commerce endpoints, no actual payments, no domain authority assertion. This proves neither discovery conformance nor a novel negotiation method.

## Bindings and verification

A test grant binds transaction, client, exact terms SHA-256 and expiry. Both merchant and receiver reject unauthorized effects. The canonical encoding is sorted JSON using only ASCII keys/values and integer quantities; this is **not** general RFC 8785 canonical JSON. The fixed fixture clock prevents claims about real-world expiry. The receiver generates a stable effect identity from transaction and terms and uses an atomic SQLite unique insertion. If a merchant loses a response it can retry that same effect.

The merchant and observer provide a locally signed object shaped as an in-toto Statement v1: a subject with the immutable commitment digest, a reserved experimental predicate type, transaction, domain, status. HMAC keys are public test fixtures, not production identity or DSSE/RFC 9421 signatures. A valid merchant statement alone is an informed merchant-claim baseline, not independently assessed fulfillment. The candidate verifies both statements, including role, digest, transaction, domain and agreement; missing, incompatible, forged or conflicting observation is unknown/defer. A scope violation is rejected before effects.

## Current limitations and next decisions

No real merchant integration, separate trust administration, revocation, actual TLS or production auth, schema negotiation beyond the tested subset, true dropped connection (simulated HTTP 503 after receiver commit), payments, general execution engine, load or third-party conformance. The source must remain reproducible. Future tests should compare actual upstream transport/conformance, authenticate independently operated observers, implement real request failure and concurrency, add standards-compatible adapters, and measure merchant integration effort. Stop or narrow the profile if existing implementations already solve the objective.

## Agency adapter (experimental)

An agent messaging transport may carry the commitment lifecycle without owning outcome semantics. EXP-034 implements a narrow A2A v0.3-shaped synchronous exchange: discover a provider card, request a fixed-price offer, accept only within synthetic scope, execute against the offer digest, and return a task artifact containing the accepted terms digest and output digest. A completed task is a service claim, not proof that the accepted terms were fulfilled. An output hash detects a change to bytes, not whether the bytes satisfy a requirement. Inspect the actual artifact against a separately defined service predicate where possible. The agency pilot is not the full durable HTTP contract above, has no production identity or persistent authorization, and does not implement official A2A SDK conformance.

## Official SDK agency adapter — implemented research profile

EXP-035 executes the actual official A2A JSON-RPC SDK and MCP HTTP SDK. A known
provider card advertises schema validation, the buyer obtains exact terms, and
a sandbox authority signs the audience, transaction, quote digest, expiry and
synthetic maximum cost with an ephemeral Ed25519 key. The MCP receiver validates
the signature, scope and document digest before work, uses a SQLite primary key
for the transaction and cannot repeat its persisted effect on a matching retry.
A separate read-only observer process signs the actual stored report and bound
terms digest. The buyer checks the observer public key supplied by the harness
and the submitted artifact against an independently specified expected result.

This is a local application profile, not a new transport, full A2A/MCP
conformance, a production trust registry or externally independent observer.
The restricted integral JSON encoding normalizes whole-valued protobuf numbers
before hashing; do not claim general JSON canonicalization. Actual service and
tool HTTP messages are captured in the evidence bundle. No production settlement,
user identity, revocation, TLS or real connection loss is represented.

### Optional merchant website entry (EXP-036)

The local merchant hosts a visible `Connect an agent` link leading to quote
review and a separate explicit synthetic authorization form. Its HTML advertises
the existing same-origin A2A `/.well-known/agent-card.json` via a JSON alternate
link (the HTML discovery convention is project-defined, not an A2A standard).
The actual Python and TypeScript SDKs resolve the same card and native JSON-RPC
interface, then send the existing `quote` and `execute` data parts. Both share
the existing receiver and signed evidence rule. Browser authorization and the
open loopback fixture issuer are deliberately synthetic; neither establishes
production authorization or delegation. Discovery, task completion, artifact
extraction and verification are separately recorded. The public Pages replay
does not claim to provide a live service endpoint.

### Models propose; authorization is enforced (EXP-037)

Optional model decisions may determine whether the provider offers a supported
service and whether the buyer proposes acceptance. Neither decision alone
authorizes an effect. The actual quote remains bound to a fixed service, input
digest, transaction and price. The test harness enforces the configured buyer
budget before requesting a scoped grant; the receiver checks exact signed
scope. Three over-budget model proposals were blocked before a grant was issued.
This guard is currently enforced by the supervising buyer, not a portable
receiver-verifiable user delegation. The next security milestone is to move
that independent bound to the service-side authorization contract and test a
client that deliberately bypasses the buyer guard.

### Adopted contract evidence profile (EXP-039)

A buyer-approved typed predicate and source digest determine the claim, not
a prewritten report. The actual upstream in-toto verifier validates the
buyer-signed layout, designated provider and witness signatures, strict
artifact bindings, and trusted local inspection against current delivered
bytes. The contract compiler selects only fixed known inspection code; it
does not execute commands from delivered data. The witness obtains the
customer source and delivered artifact from separate HTTP origins. Missing
designated evidence is unknown/defer; an authentic false claim cannot
override the predicate. Independent organizations and non-digital claims
remain open; this profile does not repair missing merchant acceptance or
concurrent commitment races or grant production authority.


### Closed commitment kernel (EXP-038 v1)

The earlier local HMAC interface above documents immutable historical studies, not the new hardened implementation. The current local HTTP service uses a restricted typed integral/ASCII terms profile and role-bound Ed25519 JWTs from actual PyJWT. A delegation binds a transaction, principal, audience, budget, exact terms digest and expiry. The merchant creates and persists a distinct signed receipt under an atomic write transaction before returning it. The receiver independently verifies both and stores a unique transaction effect with both token digests. A matching idempotent retry may return the existing effect; a conflicting grant, absent proof, invalid signature, scope or budget may not. The merchant role is trusted not to sign conflicting receipts outside this kernel; external trust and revocation remain open. This is not a general JCS implementation or OAuth conformance. The observer's signed status is recorded; fulfillment must be evaluated separately by the contract evidence profile. Existing A2A/MCP paths remain historical or unintegrated with this kernel.
