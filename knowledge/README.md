# Source and claim ledger

Updated 2027-01-02. This is not independent peer review. It identifies exactly what was read or inspected and what it changes. A pinned file digest verifies bytes, not truth; the release workflow checks local numerical assertions, not the correctness of natural-language inference.

## External evidence

### okfctl · okfctl — Chris West

[Primary source](https://github.com/cwest/okfctl/blob/c7471ce8be2bfefcb067413a179b56456d5f9c5d/README.md) · c7471ce8be2bfefcb067413a179b56456d5f9c5d · documentation inspected · reviewed 2026-12-30

**Location:** README lines 9–17, 28–48, 58–81, 95 onward

**Source claim (paraphrased):** The documented CLI validates Markdown knowledge bundles, detects missing cross-references in strict linting, and records source IDs for citations.

**Research impact:** Adopt source identifiers, cross-references and a failing CI check. Use its organization and runnable quickstart as the repository quality target.

**Limit:** README inspection only; we have not installed or run okfctl or claimed OKF conformance.

SHA-256 of inspected file: `8e1f44d8ff08a6e1cd2864309d385bbf957b6875aaf54a1e877dac87965358bb`

### ucp-reference · UCP reference implementation

[Primary source](https://github.com/Universal-Commerce-Protocol/ucp/blob/803afbb8013d7bd93a8312d2f55ebdb3a98c7e8e/reference/README.md) · 803afbb8013d7bd93a8312d2f55ebdb3a98c7e8e · documentation inspected · reviewed 2026-12-30

**Location:** reference/README.md lines 1–26, 177–218, 270–302

**Source claim (paraphrased):** The in-tree example derives operations from a business profile, negotiates capabilities, supports REST and MCP, validates payloads and replays matching idempotency keys.

**Research impact:** Use the pinned example and its conformance cases as a competent baseline for discovery, schema negotiation and transport. Do not introduce a competing discovery protocol without a measured need.

**Limit:** Read source documentation at exact revision; upstream make check has not been run by us. Draft-coupled, in-memory example.

SHA-256 of inspected file: `0bd90e96ccdb8c796ad860b0045ccbe7d9559b4d4212f87afde0333f9d1a3940`

### ucp-samples · UCP merchant sample

[Primary source](https://github.com/Universal-Commerce-Protocol/samples/blob/34c6ca8cbb03f42aeb1af40a5ca536580958c04b/README.md) · 34c6ca8cbb03f42aeb1af40a5ca536580958c04b · documentation inspected · reviewed 2026-12-30

**Location:** README lines 19–64, Current Samples

**Source claim (paraphrased):** The repository documents an existing transitional Python Flower Shop with a FastAPI/SQLite server and client; the larger Sample Store is described as forthcoming.

**Research impact:** Inspect and exercise the existing local sample, not a nonexistent full-stack store. Compare integration code and error cases against relevant UCP schemas.

**Limit:** Transitional sample targets 2026-04-08; no third-party checkout executed and no upstream tests run here.

SHA-256 of inspected file: `0766112ae1645974162d19867fd825d837487fe959a2c2184ae91c55ab749b24`

### acp · Agentic Commerce Protocol — checkout schema

[Primary source](https://github.com/agentic-commerce-protocol/agentic-commerce-protocol/blob/7fdd78df677a94dce04c770644b0fbbb1401272b/spec/2026-04-17/openapi/openapi.agentic_checkout.yaml) · 7fdd78df677a94dce04c770644b0fbbb1401272b · schema inspected · reviewed 2026-12-30

**Location:** Checkout create responses lines 78–109; components.responses lines 464–496

**Source claim (paraphrased):** The versioned checkout schema defines replayed success, in-flight collisions and conflicting idempotency payloads.

**Research impact:** Do not describe retry handling as absent from ACP. Compare a capable schema-matching baseline with receiver-side service completion.

**Limit:** Schema inspection only, not a merchant conformance result.

SHA-256 of inspected file: `2a0aa239b4aed50732461d9b7e443ad98d5c2d3431277899433ead07cbd4fc55`

### acp-webhook · Agentic Commerce Protocol — order webhook schema

[Primary source](https://github.com/agentic-commerce-protocol/agentic-commerce-protocol/blob/7fdd78df677a94dce04c770644b0fbbb1401272b/spec/2026-04-17/openapi/openapi.agentic_checkout_webhook.yaml) · 7fdd78df677a94dce04c770644b0fbbb1401272b · schema inspected · reviewed 2026-12-30

**Location:** lines 8–43, 77–153; order_update examples

**Source claim (paraphrased):** Signed merchant webhook events include order and fulfillment state; order progress is not absent from ACP.

**Research impact:** Compare signed merchant order snapshots with separately justified evidence; do not equate a merchant assertion with independent observation.

**Limit:** Not a claim that ACP cannot express additional evidence; no live webhook or signature test.

SHA-256 of inspected file: `10f84a9a20658d1990bd514017c8ad8494d8c65bd30568f476da1883b747c1c9`

### attestation · in-toto Attestation Framework — Statement v1

[Primary source](https://github.com/in-toto/attestation/blob/e3812a5945cb419e3829a416ea7fbed3e725bae2/spec/v1/statement.md) · e3812a5945cb419e3829a416ea7fbed3e725bae2 · schema inspected · reviewed 2026-12-30

**Location:** lines 1–24, 34–61

**Source claim (paraphrased):** An attestation statement relates a typed predicate to an identified subject; the subject is intended to remain immutable.

**Research impact:** Compare a commitment digest as the subject of an existing attestation shape and use a different domain predicate rather than inventing an evidence envelope.

**Limit:** Specification inspection only; no claim of standard-conformant implementation or physical truth.

SHA-256 of inspected file: `cbe684a18b812b8b613d9202eb43b2ea24477f91a2ad6ca5be935185a455ebea`

### kudu · Apache Kudu retry and failover design

[Primary source](https://github.com/apache/kudu/blob/ccdb6dab8887d19c4e5402ecff61a925f0e4153c/docs/design-docs/rpc-retry-and-failover.md) · ccdb6dab8887d19c4e5402ecff61a925f0e4153c · design inspected · reviewed 2026-12-30

**Location:** Motivation and problem breakdown, lines 23–35; Design options lines 37–65

**Source claim (paraphrased):** The design explicitly derives four retry problems from RIFL: request identity, durable completion information, locating completion after retry, and cleanup.

**Research impact:** Extend recovery tests to include state relocation, record reclamation and bounded retry windows. EXP-032 is a known-mechanism local test, not a novel retry algorithm.

**Limit:** Design document review, not proof of current Kudu runtime guarantees; Kudu has not been executed.

SHA-256 of inspected file: `87623394d8a879e448914a50f7481e1ca0d79904f82c690f4495ba6137a42815`

### xing2001 · Xing, Wan, Rustogi & Singh — A Commitment-Based Approach for Business Process Interoperation

[Primary source](https://www.csc2.ncsu.edu/faculty/mpsingh/papers/databases/ieice-xing-wan-rustogi-singh-01.pdf) · IEICE E84-D(10), October 2001 · paper sections read · reviewed 2026-12-30

**Location:** Abstract and Introduction, pp. 1324–1325

**Source claim (paraphrased):** The paper describes heterogeneous autonomous business partners, commitment manipulation and revision, a service-agreement metamodel and persistent dynamic re-execution.

**Research impact:** Withdraw any suggestion that decentralized business commitments and revisions are themselves novel. Compare explicit commitment lifecycle states and exception semantics before drafting ours.

**Limit:** Read abstract and introductory contribution description; did not reproduce its implementation or establish whether contemporary systems use it.

### telang-singh · Telang & Singh — Specifying and Verifying Cross-Organizational Business Models: An Agent-Oriented Approach

[Primary source](https://www.csc2.ncsu.edu/faculty/mpsingh/papers/mas/TSC-12-business.pdf) · Author-hosted manuscript, accepted 2010 per manuscript · paper sections read · reviewed 2026-12-30

**Location:** Abstract and Introduction, pp. 1–2

**Source claim (paraphrased):** The authors describe declarative commitments, mapping to operational models, temporal model checking and a quote-to-cash evaluation.

**Research impact:** Separate promised business outcomes from particular message ordering; evaluate whether existing commitment patterns and model checking already supply the semantics we need.

**Limit:** Reviewed abstract and introductory claims, not all formal proofs or evaluation data; no replica run.

### rifl2015 · Lee, Park, Kejriwal, Matsushita & Ousterhout — Implementing Linearizability at Large Scale and Low Latency

[Primary source](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf) · SOSP 2015 · paper sections read · reviewed 2026-12-30

**Location:** Abstract, Section 3; author's Stanford publication list

**Source claim (paraphrased):** RIFL uses an execution identity and durable completion metadata associated with data so retried calls can recover the prior result; leasing controls completion-record reclamation.

**Research impact:** Use RIFL as recovery prior art and test bounded cleanup and retry behavior. Do not assert novelty for downstream deduplication.

**Limit:** Paper review, not reproduced performance; distributed data operations have different assumptions from physical service fulfillment.

### ucp-negotiation-code · UCP reference capability negotiation implementation

[Primary source](https://github.com/Universal-Commerce-Protocol/ucp/blob/803afbb8013d7bd93a8312d2f55ebdb3a98c7e8e/reference/business/negotiation.py) · 803afbb8013d7bd93a8312d2f55ebdb3a98c7e8e · source inspected and actual subset executed · reviewed 2026-12-30

**Location:** negotiate and relevant functions, reference/business/negotiation.py

**Source claim (paraphrased):** The unmodified function selects the highest mutually supported capability version and prunes orphaned extensions. The relevant function filters response capabilities. Both are executed by the reusable merchant adapter.

**Research impact:** Promoted exact pinned source into infrastructure/ as an Apache-licensed vendored component. EXP-033 tests the actual function over loopback HTTP in both service domains and rejects unsupported versions/orphans. Do not design a replacement negotiation algorithm.

**Limit:** Only these functions executed in our own local transport; upstream generated schemas, full reference server, transport and conformance tests not executed.

SHA-256 of inspected file: `e2c48bab34312c5e049a3130d5b5e491130d6bc0e2f1697305de6012cdf8eec0`

### ucp-negotiation-checks · UCP reference negotiation checks and regression examples

[Primary source](https://github.com/Universal-Commerce-Protocol/ucp/blob/803afbb8013d7bd93a8312d2f55ebdb3a98c7e8e/reference/check/negotiation.py) · 803afbb8013d7bd93a8312d2f55ebdb3a98c7e8e · source test cases inspected · reviewed 2026-12-30

**Location:** check_negotiation, hand-worked intersection cases and relevance checks

**Source claim (paraphrased):** The upstream suite explicitly checks unsupported versions, orphan extensions, highest common versions and operation relevance.

**Research impact:** Use upstream failure examples to derive actual architecture tests rather than inventing unsupported-version semantics. EXP-033 uses its own fixed cross-client cases for unsupported protocol and orphaned extension.

**Limit:** Upstream tests inspected, not executed: complete harness depends on generated schema artifacts and unavailable ucp-schema toolchain.

SHA-256 of inspected file: `9300533a38d2833666a8638014c82e627f07c701e8265d5afcddbecb730d4ec5`

### a2a-v03 · Agent2Agent v0.3 protocol specification

[Primary source](https://github.com/a2aproject/A2A/blob/8d57eba286de756176892518a8fc39b0ac2ccefb/docs/specification.md) · 8d57eba286de756176892518a8fc39b0ac2ccefb · versioned specification inspected; narrow handwritten subset exercised · reviewed 2026-12-30

**Location:** §5 agent discovery and well-known Agent Card; §6 message, parts and artifact; §7 message/send; authentication requirements

**Source claim (paraphrased):** Agent Cards describe capabilities, skills, endpoints and authentication; messages carry data parts and artifacts represent generated task outputs. The specification also addresses authentication.

**Research impact:** Use existing agent messaging structures for buyer/provider interaction; add exact terms and deterministic artifact checking as application semantics, not new transport.

**Limit:** Our stdlib loopback pilot uses a narrow synchronous subset without complete authentication, error handling or conformance. No claim the specification prevents verified artifacts.

SHA-256 of inspected file: `ce35a9f331ef3e679bc7834c98149d42129ab0b87d552bcb7446faa941d81329`

### a2a-sdk · Official Python SDK for A2A

[Primary source](https://github.com/a2aproject/a2a-python/blob/b2d1b4b0353fc82be091435103a163f8a95f5344/README.md) · b2d1b4b0353fc82be091435103a163f8a95f5344 · pinned README inspected · reviewed 2026-12-30

**Location:** Compatibility matrix lines 43–51; install options lines 65–77; license line 123

**Source claim (paraphrased):** The Apache-licensed SDK documents v1.0 transports with v0.3 compatibility mode and installable core/server extras.

**Research impact:** Next compare actual SDK-backed independently runnable agents rather than maintain a handwritten transport. The current sample is a boundary test only.

**Limit:** README only; SDK not installed or executed in EXP-034.

SHA-256 of inspected file: `f3c8bde1f66c70d1f0cd0e9d95b1bee1515dbfd6e3b537b983d5b7ccb496298c`

### a2a-sdk-v141 · Official A2A SDK v1.4.1

[Primary source](https://github.com/a2aproject/a2a-python/blob/30c76b0d25a1f49bdc548466ebcc42ab9f740c11/README.md) · 30c76b0d25a1f49bdc548466ebcc42ab9f740c11 · pinned documentation, installed release and actual HTTP client/server executed · reviewed 2026-12-30

**Location:** Compatibility and HTTP server extras, lines 25–72

**Source claim (paraphrased):** The SDK offers current Agent2Agent JSON-RPC, REST and other transports including compatibility for earlier protocol versions.

**Research impact:** Replace the handwritten transport with actual SDK client, AgentCard and task lifecycles; preserve domain verification as application semantics.

**Limit:** Installed a2a-sdk 1.4.1 and exercised A2A 1.0 JSON-RPC over local HTTP; no full upstream conformance suite or independent third-party client.

SHA-256 of inspected file: `4f504a88a4c169c26cfa6bc2a25acbff8799f1adb3d8847a6b6b66e3343b6dc8`

### a2a-sdk-route · A2A SDK JSON-RPC route implementation

[Primary source](https://github.com/a2aproject/a2a-python/blob/30c76b0d25a1f49bdc548466ebcc42ab9f740c11/src/a2a/server/routes/jsonrpc_routes.py) · 30c76b0d25a1f49bdc548466ebcc42ab9f740c11 · source inspected and installed route factory executed · reviewed 2026-12-30

**Location:** create_jsonrpc_routes implementation, imports and dispatcher registration

**Source claim (paraphrased):** The SDK route factory delegates requests to JsonRpcDispatcher and constructs a Starlette POST route.

**Research impact:** Use the actual route factory with SDK executor and task store. Smoke work showed a submitted Task must be enqueued before update events and protobuf numeric values need explicitly scoped handling.

**Limit:** Pinned released package and source inspected. The experiment uses a narrow application service, not the complete SDK contract or transport conformance benchmark.

SHA-256 of inspected file: `6de8528c98b49e5ea81a2037c055491d9c040678e97405ad3f335823f0a6c00f`

### mcp-sdk-v241 · Official MCP Python SDK v2.4.1

[Primary source](https://github.com/modelcontextprotocol/python-sdk/blob/8472c8a24364fe3015cae5948de5f58904edd708/README.md) · 8472c8a24364fe3015cae5948de5f58904edd708 · pinned docs and installed SDK server/client executed · reviewed 2026-12-30

**Location:** Schemas from types lines 25–37; MCPServer and Client examples lines 58–117; MIT license

**Source claim (paraphrased):** The tool SDK exposes type-derived tool schemas, transport support and public clients; HTTP client and server examples are provided.

**Research impact:** Use the SDK for actual schema validation receiver, discovery, tool listing and invocation instead of homemade tool calls. The tested generic dict return was a text JSON result requiring explicit parsing.

**Limit:** Installed 2.4.1, actual HTTP SDK version negotiated 2026-07-28. No extension/authorization conformance claim; application grant verified by receiver.

SHA-256 of inspected file: `00a07234db37f4ddb51ae976a3d23e3b98c6509befcaca75f2aee327912edd09`

### mcp-sdk-v2-protocol · MCP v2 protocol changes

[Primary source](https://github.com/modelcontextprotocol/python-sdk/blob/8472c8a24364fe3015cae5948de5f58904edd708/docs/whats-new.md) · 8472c8a24364fe3015cae5948de5f58904edd708 · primary SDK documentation read and specified exchange observed · reviewed 2026-12-30

**Location:** First-class client around line 44; protocol change lines 162–170

**Source claim (paraphrased):** The new protocol version passes version and client capability metadata per request; server/discover replaces the older initialization handshake for current clients.

**Research impact:** Archive actual server/discover, tools/list and tools/call records with per-request protocol metadata; avoid conflating the older handshake with the current one.

**Limit:** Observed actual 2026-07-28 interactions in EXP-035; did not test old client fallback.

SHA-256 of inspected file: `81e22d776d1c80dac66220eaa169ca8a435b66e1f65281d84cf8ff3b3b4d2a67`

### a2a-typescript-sdk · Official A2A TypeScript SDK

[Primary source](https://github.com/a2aproject/a2a-js/blob/29417a5bb4038f804f310ce4fffd267a9375aa90/README.md) · 29417a5bb4038f804f310ce4fffd267a9375aa90 · pinned release installed and exercised · reviewed 2026-12-30

**Location:** README compatibility and client overview

**Source claim (paraphrased):** The official SDK implements native A2A protocol version one with JSON-RPC, REST and gRPC client and server support.

**Research impact:** Use the installed pinned SDK native JSON-RPC client as a separately implemented peer, not handwritten protocol emulation.

**Limit:** Actual SDK package version 1.3.0 with npm integrity locked, one local invoice application and native JSON-RPC; not full conformance or separately operated business.

SHA-256 of inspected file: `17c91c04c633c92f0466da5d644f5c902e7e14038f4c341271d0463524a147fe`

### a2a-typescript-factory · Official TypeScript SDK ClientFactory

[Primary source](https://github.com/a2aproject/a2a-js/blob/29417a5bb4038f804f310ce4fffd267a9375aa90/src/client/factory.ts) · 29417a5bb4038f804f310ce4fffd267a9375aa90 · pinned release installed and exercised · reviewed 2026-12-30

**Location:** src/client/factory.ts ClientFactory.createFromUrl and transport selection

**Source claim (paraphrased):** The client factory resolves a published card then selects a transport from supported interfaces.

**Research impact:** Reuse native card resolution and transport matching while capturing actual peer exchanges.

**Limit:** Actual SDK package version 1.3.0 with npm integrity locked, one local invoice application and native JSON-RPC; not full conformance or separately operated business.

SHA-256 of inspected file: `04d4d7385da6e041288db36407fab9340447b1ec67a9633c06d85f83cc4ccfac`

### ollama-structured-outputs · Ollama structured responses

[Primary source](https://docs.ollama.com/capabilities/structured-outputs) · live documentation reviewed 2026-12-30 · documentation inspected and local API exercised · reviewed 2026-12-30

**Location:** Generating structured JSON with a schema; tips for reliable structured outputs

**Source claim (paraphrased):** The local chat API accepts a JSON schema in the format field to constrain output structure; response validation remains a caller responsibility.

**Research impact:** Use a bounded structured decision interface; distinguish syntax from semantic budget and authorization correctness.

**Limit:** One actual installed model; no guarantee that schema-compliant decisions obey budget or intent.

### intoto-full-verifier-v31 · in-toto 3.1.0 full verification engine

[Primary source](https://github.com/in-toto/in-toto/blob/c82fe5d21aaa61c7f1a213db20a46f10bb3f411a/in_toto/verifylib.py) · c82fe5d21aaa61c7f1a213db20a46f10bb3f411a · pinned source inspected and installed file byte matched; actual library exercised · reviewed 2026-12-31

**Location:** in_toto_verify workflow: verify layout, link signatures and threshold, artifact rules, local inspection

**Source claim (paraphrased):** Full verification authenticates owner layout and functionaries, enforces artifact rules, and executes trusted inspection; reported command alignment is a warning, not a hard safety check.

**Research impact:** Adopt signed layout and actual inspections for bounded digital contract predicates. Do not create competing signature/attestation mechanism. Actual UBL evidence composition and manual/compiled signed policies reach identical local results in 96 pairs; use existing link mechanism.

**Limit:** One installed upstream implementation under local trust; no full organizational or general service interoperability.

SHA-256 of inspected file: `2ea9a84c1f2cd44cfd16106f8c9139db216d035e7852ba2f92cac018689cd585`

### jwt-bcp · JWT Best Current Practices

[Primary source](https://www.rfc-editor.org/rfc/rfc8725.html) · RFC 8725 · primary specification or documentation reviewed; bounded method exercised · reviewed 2026-12-31

**Location:** Section 3 validation recommendations

**Source claim (paraphrased):** Explicit token typing, algorithm and identity validation separate contexts.

**Research impact:** Pin EdDSA, role-specific type, signing key, issuer and audience.

**Limit:** No full conformance, production deployment or cross-organization trust claim.

### rar · OAuth Rich Authorization Requests

[Primary source](https://www.rfc-editor.org/rfc/rfc9396.html) · RFC 9396 · primary specification or documentation reviewed; bounded method exercised · reviewed 2026-12-31

**Location:** Sections 2 and 9

**Source claim (paraphrased):** Structured authorization details carry fine-grained authority and resource servers enforce granted scope.

**Research impact:** Compare the local grant with portable authorization details; the existing profile is not full OAuth.

**Limit:** No full conformance, production deployment or cross-organization trust claim.

### sqlite-transaction · SQLite Transaction Control

[Primary source](https://www.sqlite.org/lang_transaction.html) · online documentation · primary specification or documentation reviewed; bounded method exercised · reviewed 2026-12-31

**Location:** Sections 2 and 2.2

**Source claim (paraphrased):** One write transaction at a time; immediate transactions acquire write access.

**Research impact:** Serialize commitment compare-and-insert before responding.

**Limit:** No full conformance, production deployment or cross-organization trust claim.

### porcupine · Porcupine linearizability checker

[Primary source](https://github.com/anishathalye/porcupine/tree/v1.3.1) · v1.3.1 · primary source or installed upstream implementation inspected and exercised in preliminary checks · reviewed 2026-12-31

**Location:** Model and CheckOperationsVerbose API

**Source claim (paraphrased):** Actual operation histories checked against pure sequential state model.

**Research impact:** Adopt independent API history oracle for captured race histories.

**Limit:** Retrospective on EXP-038, not an independently repeated workload.

### tlc · TLA+ TLC model checker

[Primary source](https://github.com/tlaplus/tlaplus/releases/download/v1.8.0/tla2tools.jar) · downloaded artifact SHA-256 recorded in research-design/EXP-040-v1/README.md · primary source or installed upstream implementation inspected and exercised in preliminary checks · reviewed 2026-12-31

**Location:** finite model checking

**Source claim (paraphrased):** TLC checked bounded model invariants; separate counterexamples in legacy abstraction.

**Research impact:** Track commitment and effect safety in a versioned formal model.

**Limit:** Small finite model, not a proof of implementation, distributed agreement or liveness.

### jcs · JSON Canonicalization Scheme

[Primary source](https://www.rfc-editor.org/rfc/rfc8785.html) · RFC 8785 · primary source or installed upstream implementation inspected and exercised in preliminary checks · reviewed 2026-12-31

**Location:** Canonical serialization and sorting rules

**Source claim (paraphrased):** Canonical representation allows consistent hash and signature across implementations.

**Research impact:** Use JCS in explicit new profile only; keep historical digest algorithms frozen.

**Limit:** Only generated inputs and strict local validation subset tested.

### jcs-python · Trail of Bits Python RFC 8785 implementation

[Primary source](https://github.com/trailofbits/rfc8785.py) · 0.1.4 installed package · primary source or installed upstream implementation inspected and exercised in preliminary checks · reviewed 2026-12-31

**Location:** rfc8785.dumps

**Source claim (paraphrased):** Actual package produced canonical bytes used in cross-language comparison.

**Research impact:** Reuse maintained implementation instead of building own cryptographic serializer.

**Limit:** No universal implementation conformance claimed.

### jcs-js · JavaScript canonicalize

[Primary source](https://github.com/erdtman/canonicalize) · 2.1.0 installed package · primary source or installed upstream implementation inspected and exercised in preliminary checks · reviewed 2026-12-31

**Location:** npm canonicalize call

**Source claim (paraphrased):** Independent JS package produced canonical bytes for the same inputs.

**Research impact:** Cross-language oracle for accepted profile.

**Limit:** Constructed and generated inputs only.

### hypothesis · Hypothesis stateful testing

[Primary source](https://hypothesis.readthedocs.io/en/latest/stateful.html) · 6.179.0 installed package · primary source or installed upstream implementation inspected and exercised in preliminary checks · reviewed 2026-12-31

**Location:** RuleBasedStateMachine and invariants

**Source claim (paraphrased):** Generated operation sequences against actual kernel.

**Research impact:** Add repeatable generated durability and authorization checks.

**Limit:** One generated local workload; no statistical sampling guarantee.

### rar-implementation · Authelia OAuth2 provider authorization details

[Primary source](https://github.com/authelia/oauth2-provider/tree/2ed833ace30e226bac9a82202345a6a2511e1199) · 2ed833ace30e226bac9a82202345a6a2511e1199 · primary standard/documentation reviewed; actual implementation exercised where specified · reviewed 2026-12-31

**Location:** authorization_details.go; authorization_details_type_handler.go

**Source claim (paraphrased):** Actual parser and typed assignment narrow common fields and preserve exact type-specific extra members.

**Research impact:** Reuse RAR shape and explicit resource policy; do not infer budget ordering in generic assignment.

**Limit:** Local actual Go tests, no OAuth server or remote token flow.

### odrl-evaluator · SolidLab Research ODRL Evaluator

[Primary source](https://github.com/SolidLabResearch/ODRL-Evaluator/tree/194894a045886dd8ac5ceda9e0df5b9ddb7a2d52) · 194894a045886dd8ac5ceda9e0df5b9ddb7a2d52 · primary standard/documentation reviewed; actual implementation exercised where specified · reviewed 2026-12-31

**Location:** ODRL-Support.md and ODRLEngineMultipleSteps

**Source claim (paraphrased):** Actual reasoner computes activation and premises; upstream duty support absent.

**Research impact:** Reuse vocabulary with explicit narrow action, add duty/evidence appraisal separately.

**Limit:** Tested implementation subset, not a flaw of ODRL specification.

### odrl-22 · ODRL Information Model

[Primary source](https://www.w3.org/TR/odrl-model/) · W3C Recommendation 2.2 · primary standard/documentation reviewed; actual implementation exercised where specified · reviewed 2026-12-31

**Location:** Permission, duties, constraints

**Source claim (paraphrased):** Policy vocabulary supports permissions, prohibitions, duties and constraints.

**Research impact:** Compare and reuse compatible permission vocabulary.

**Limit:** No general contractual or legal inference.

### ubl-25 · OASIS UBL

[Primary source](https://docs.oasis-open.org/ubl/os-UBL-2.5/UBL-2.5.html) · 2.5 OASIS Standard · primary standard/documentation reviewed; actual implementation exercised where specified · reviewed 2026-12-31

**Location:** Order, OrderResponse, ReceiptAdvice XSD

**Source claim (paraphrased):** Actual official schema validates structures including mismatched references. Two expanded service evidence runs validate 264/264 documents but semantic evidence gate refuses invalid signed claims.

**Research impact:** Adopt procurement references, check exact accepted contract and evidence across messages separately. Compose with signed in-toto and separately obtained domain observations; schema validity does not imply truthful fulfillment.

**Limit:** No Peppol conformance or commercial/legal fulfillment.

### peppol-ordering · Peppol BIS Ordering

[Primary source](https://docs.peppol.eu/poacc/upgrade-3/profiles/28-ordering/) · 3.3 · primary standard/documentation reviewed; actual implementation exercised where specified · reviewed 2026-12-31

**Location:** Process, service ordering, response codes and references

**Source claim (paraphrased):** Order exchange includes accepted, rejected and changed responses.

**Research impact:** Compare exact procurement lifecycle using versioned profile before choosing new exchange semantics.

**Limit:** Documentation fit-gap only; not actual Peppol profile validation.

### scitt-rfc · SCITT Architecture

[Primary source](https://datatracker.ietf.org/doc/rfc9943/) · RFC 9943 · primary standard/documentation reviewed; actual implementation exercised where specified · reviewed 2026-12-31

**Location:** Issuer, transparency service, signed statement receipt

**Source claim (paraphrased):** Transparency provides auditable registration; not the truth of statements.

**Research impact:** Attach inclusion receipts to signed evidence as optional accountability layer.

**Limit:** Not a commitment consensus or external witness.

### scittles · Scittles transparency service

[Primary source](https://github.com/vcon-dev/scittles/tree/6653ab2da4ef5cebf5a02688be124c5759087b30) · 6653ab2da4ef5cebf5a02688be124c5759087b30 · primary standard/documentation reviewed; actual implementation exercised where specified · reviewed 2026-12-31

**Location:** API register and receipt, core receipts and Merkle tree

**Source claim (paraphrased):** Actual service accepted conflicting signed claims, independently recomputed receipt proof and verified signatures.

**Research impact:** Keep issuance policy and contract assessment outside transparency inclusion.

**Limit:** Local ASGI API and test issuer keys; current payload hash deduplication, not general conformance.

### nist-7878 · Combinatorial Coverage Measurement

[Primary source](https://csrc.nist.gov/pubs/ir/7878/final) · NIST IR 7878 · primary standard/documentation reviewed; actual implementation exercised where specified · reviewed 2026-12-31

**Location:** t-way interaction coverage

**Source claim (paraphrased):** Coverage measures factor combinations, not merely test count.

**Research impact:** Report feasible pairwise coverage of frozen authorization grid plus mandatory attacks.

**Limit:** No probabilistic reliability inference.

### shacl · Shapes Constraint Language

[Primary source](https://www.w3.org/TR/shacl/) · W3C Recommendation · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** Core validation and closed shapes

**Source claim (paraphrased):** Validate graph structure and cardinality.

**Research impact:** Used actual pySHACL to reject incomplete or duplicate RDF fields.

**Limit:** Shape validity does not establish authorization or truth.

### skos · SKOS Mapping Properties

[Primary source](https://www.w3.org/TR/skos-reference/) · W3C Recommendation · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** Section 10 mapping relationships

**Source claim (paraphrased):** Exact, close, broader and narrower mapping relationships distinguish different alignment types.

**Research impact:** Pin approved exact local mapping; closeMatch never grants authority.

**Limit:** Concept links do not establish business equivalence by themselves.

### owl-s · OWL-S Semantic Markup for Web Services

[Primary source](https://www.w3.org/submissions/OWL-S/) · 2004 W3C submission · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** Service profile, process model and grounding

**Source claim (paraphrased):** Prior art expresses semantic service discovery and invocation.

**Research impact:** Compare actual service interface and contract semantics; no novelty claim for describing services.

**Limit:** Document review, not an implementation test.

### wot-td · Web of Things Thing Description 1.1

[Primary source](https://www.w3.org/TR/wot-thing-description11/) · W3C Recommendation · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** Properties, actions, events, forms and semantic annotations

**Source claim (paraphrased):** Machine-readable affordances and protocol bindings.

**Research impact:** Compare thin public service interface independent of private enterprise model.

**Limit:** Document review, not full TD implementation.

### rdf-canon · RDF Dataset Canonicalization

[Primary source](https://www.w3.org/TR/rdf-canon/) · RDFC-1.0 · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** Dataset isomorphism and canonical quads

**Source claim (paraphrased):** Graph canonicalization does not infer equivalence of different vocabularies.

**Research impact:** Keep canonical agreement encoding distinct from semantic alignment.

**Limit:** Document review; current mapping hashes exact source bytes.

### postgres-range · PostgreSQL Range Types

[Primary source](https://www.postgresql.org/docs/16/rangetypes.html) · PostgreSQL 16 · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** Constraints on ranges

**Source claim (paraphrased):** GiST exclusion prevents overlapping range pairs.

**Research impact:** Actual PostgreSQL enforces resource interval uniqueness across transaction IDs.

**Limit:** Bounded local resource store; does not establish fulfillment or custody.

### icalendar · iCalendar

[Primary source](https://www.rfc-editor.org/rfc/rfc5545.html) · RFC 5545 · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** VEVENT DTSTART and non-inclusive DTEND

**Source claim (paraphrased):** Half-open interval semantics support interoperable scheduling.

**Research impact:** Normalize explicit time zones and half-open reservation bounds.

**Limit:** No full iCalendar or CalDAV implementation.

### owl-open-world · OWL 2 Primer

[Primary source](https://www.w3.org/TR/owl2-primer/) · W3C Recommendation · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** Open-world assumption

**Source claim (paraphrased):** Missing fact can be unknown rather than false.

**Research impact:** Missing transactional meaning blocks or holds effect independently of ontology inference.

**Limit:** No OWL reasoning engine exercised in this study.

### rdflib · RDFLib

[Primary source](https://github.com/RDFLib/rdflib) · 7.1.4 installed · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** Graph parse, RDF terms

**Source claim (paraphrased):** Actual RDF graph parsing used for seller local representation.

**Research impact:** No need to mandate common private schema.

**Limit:** Local RDF fixture graph only.

### pyshacl · pySHACL

[Primary source](https://github.com/RDFLib/pySHACL) · 0.30.1 installed · primary standard or implementation inspected; actual use where specified · reviewed 2026-12-31

**Location:** SHACL validate closed graph

**Source claim (paraphrased):** Actual upstream validator checked controlled graph shapes.

**Research impact:** Reuse tested shape validator before semantic agreement.

**Limit:** No general SHACL conformance claim.

### jq-1-7 · jq manual

[Primary source](https://jqlang.org/manual/v1.7/) · published document · source documentation and bounded relevant sections · reviewed 2026-12-31

**Location:** Object filters, keys, type, numeric functions

**Source claim (paraphrased):** Existing declarative filters transform JSON values and can enforce closed record shape.

**Research impact:** Actual jq 1.7 transforms used as strong mapping comparator.

**Limit:** The precision fault was our input-conversion pipeline, not proof upstream jq is defective.

### json-schema-integer · JSON Schema numeric types

[Primary source](https://json-schema.org/understanding-json-schema/reference/numeric) · published document · source documentation and bounded relevant sections · reviewed 2026-12-31

**Location:** Integer section

**Source claim (paraphrased):** Mathematically integral values remain integers independent of decimal spelling.

**Research impact:** Replace lexical-only rejection with exact representation normalization.

**Limit:** Schema semantics alone do not prevent loss of precision in a naive parser.

### rfc8259-json · JSON data interchange

[Primary source](https://www.rfc-editor.org/rfc/rfc8259.html) · published document · source documentation and bounded relevant sections · reviewed 2026-12-31

**Location:** Sections 4 and 6

**Source claim (paraphrased):** Duplicate names cause unpredictable interoperation and safe integer range supports exact cross-implementation agreement.

**Research impact:** Refuse duplicates and exact-check safe integer bounds before mapping.

**Limit:** Does not establish authority, contract semantics or business evidence.

### r2rml · RDB to RDF Mapping Language

[Primary source](https://www.w3.org/TR/r2rml/) · published document · source documentation and bounded relevant sections · reviewed 2026-12-31

**Location:** Introduction and mapping concepts

**Source claim (paraphrased):** Relational data can be mapped to RDF vocabulary without replacing the internal database.

**Research impact:** Candidate existing mapping comparator; do not claim new mapping technology.

**Limit:** Reviewed specification, not executed in EXP-044.

### jsonata · JSONata reference implementation

[Primary source](https://github.com/jsonata-js/jsonata) · published document · source documentation and bounded relevant sections · reviewed 2026-12-31

**Location:** README and API

**Source claim (paraphrased):** Existing transformation language supports reusable JSON expressions.

**Research impact:** Candidate additional declarative comparator alongside actual jq.

**Limit:** Repository documentation inspected; not executed in EXP-044.

### openapi-overlays · OpenAPI Overlay specification overview

[Primary source](https://learn.openapis.org/overlay/) · published document · source documentation and bounded relevant sections · reviewed 2026-12-31

**Location:** Overview and use cases

**Source claim (paraphrased):** Deterministic description updates may be separated from source descriptions.

**Research impact:** Candidate for deployment metadata/profile maintenance.

**Limit:** Transforms descriptions, not necessarily business semantics; not executed.

### postgres-retry · PostgreSQL serialization failure handling

[Primary source](https://www.postgresql.org/docs/16/mvcc-serialization-failure-handling.html) · PostgreSQL 16 docs · official documentation · reviewed 2026-12-31

**Location:** Serialization Failure Handling

**Source claim (paraphrased):** Retry a complete transaction after suitable rollback-class errors, not just an individual failing statement.

**Research impact:** Receiver retries rolled-back transactions with bounded attempts and preserves unknown outcomes.

**Limit:** Does not establish production resilience or exactly-once effects across remote systems.

### postgres-locking · PostgreSQL explicit locking

[Primary source](https://www.postgresql.org/docs/16/explicit-locking.html) · PostgreSQL 16 docs · official documentation · reviewed 2026-12-31

**Location:** Deadlocks and advisory locks

**Source claim (paraphrased):** Consistent lock ordering or retry can address deadlocks; advisory locks are application-defined.

**Research impact:** Transaction resource lock serializes cooperating writers while GiST remains authoritative.

**Limit:** Actual narrow race regression; no general performance claim.

### tuf-spec · The Update Framework specification

[Primary source](https://theupdateframework.github.io/specification/v1.0.34/) · official published specification or upstream repository · relevant official sections and implemented upstream client where identified · reviewed 2026-12-31

**Location:** Version 1.0.34; signed roles and client update workflow

**Source claim (paraphrased):** TUF verifies approved target metadata, version, expiration and content integrity with trusted root.

**Research impact:** Adopt TUF for signed map publication and test application epoch separately.

**Limit:** TUF does not decide business authorization or prove actual service delivery.

### python-tuf · Python TUF reference implementation

[Primary source](https://github.com/theupdateframework/python-tuf) · official published specification or upstream repository · relevant official sections and implemented upstream client where identified · reviewed 2026-12-31

**Location:** Repository README and reference API

**Source claim (paraphrased):** The upstream library implements the secure update client and metadata APIs.

**Research impact:** Actual pinned tuf 7.0.1 Updater and threshold metadata used in both arms.

**Limit:** Same engine and local administrator; not independent conformance.

### oauth-revoke · OAuth token revocation

[Primary source](https://www.rfc-editor.org/rfc/rfc7009.html) · official published specification or upstream repository · relevant official sections and implemented upstream client where identified · reviewed 2026-12-31

**Location:** Revocation endpoint and semantics

**Source claim (paraphrased):** Access-token revocation has a separate authorization-server operation.

**Research impact:** Actual issuer revoke is distinct from signed resource-effective acknowledgement; interruption and issuer outage tested. No atomicity between issuer and outbox.

**Limit:** Reviewed RFC, no OAuth revocation endpoint implemented.

### oauth-introspect · OAuth token introspection

[Primary source](https://www.rfc-editor.org/rfc/rfc7662.html) · official published specification or upstream repository · relevant official sections and implemented upstream client where identified · reviewed 2026-12-31

**Location:** RFC 7662 §2 and §4: active state, caching tradeoff, token expiry limit

**Source claim (paraphrased):** A resource can query token active state, expiry and revocation.

**Research impact:** Actual Hydra introspection composed with exact signed grant and resource-local permit. Cache deadline capped by verified JWT expiry, stale authority produces known effects before local revocation.

**Limit:** Actual Hydra exercised with local machine client and unauthenticated development admin interface; no production conformance or independent authority.

### hydra-release-v230 · Ory Hydra v2.3.0 release

[Primary source](https://github.com/ory/hydra/releases/tag/v2.3.0) · v2.3.0; source ee8c339ddada3a42529c0416897abc32bad03bbb · actual upstream binary checksum-verified and exercised · reviewed 2026-12-31

**Location:** Official Linux SQLite release binary and checksums.txt

**Source claim (paraphrased):** Ory Hydra supplies an OAuth authorization server implementing token endpoints.

**Research impact:** Use actual live introspection/revocation instead of inventing a new authority service.

**Limit:** Official checksum matched, not vendor signature validation; synthetic machine credentials and local dev mode only.

### hydra-introspection · Ory Hydra token introspection

[Primary source](https://www.ory.com/docs/hydra/guides/oauth2-token-introspection) · official documentation · endpoint documentation and actual local API probe · reviewed 2026-12-31

**Location:** OAuth2 token introspection guide

**Source claim (paraphrased):** Token introspection checks current token activity; resource server must determine whether scope and audience suffice.

**Research impact:** Compare real live decisions with offline JWT integrity; authority outage remains explicit unknown.

**Limit:** Local dev admin endpoint only; does not prove user delegation or atomic effects.

### aep-v103 · AEP v1.0.3 specification

[Primary source](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/blob/7a054435b846d25f7ad6c10acae0f908ddcda03f/spec/aep-v1.0.3.html) · 7a054435b846d25f7ad6c10acae0f908ddcda03f · specification inspected, bounded subset executed · reviewed 2027-01-01

**Location:** §§3.5, 3.7, 3.9.21, 4, 5, 6.3 and Appendix D

**Source claim (paraphrased):** AEP specifies cross-protocol signed evidence, at-authorization attestation and dispute export; does not gate execution. Shipping fields mandatory for released retail fulfillment. §3.7 describes consistency and its physical-truth limitation.

**Research impact:** Reuse evidence envelope concepts; compare service-specific contract appraisal and live effect authority independently.

**Limit:** Not a full conformance run or proof of external truth. The released specification and vectors match the final release tag.

SHA-256 of inspected file: `50e439a860de8b014706f9770d5653d85d72512e8117388e639e59376854c413`

### aep-vectors · AEP upstream conformance-vector checker

[Primary source](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/blob/7a054435b846d25f7ad6c10acae0f908ddcda03f/vectors/tools/gen_vectors.py) · 7a054435b846d25f7ad6c10acae0f908ddcda03f · actual code inspected and executed · reviewed 2027-01-01

**Location:** check_dir, check_artifact

**Source claim (paraphrased):** Upstream checker reproduces both published vector snapshots. Eight paired synthetic cases confirm signature checks alone accept two correctly signed inconsistent claims, while the rule already described in AEP rejects both.

**Research impact:** Reuse existing cryptography and semantic check; no novelty for either.

**Limit:** Only published a/b/h vector classes; no actual purchase or full §5 verifier.

SHA-256 of inspected file: `80803115dd8b2c2a56e23ba36d9e1058d307550d3d3a7eab26e116ad68c05754`

### aep-disposition · AEP issue disposition log

[Primary source](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/blob/7a054435b846d25f7ad6c10acae0f908ddcda03f/COMMENT-ROUND.md) · 7a054435b846d25f7ad6c10acae0f908ddcda03f · documentation inspected · reviewed 2027-01-01

**Location:** I20, I65, D66

**Source claim (paraphrased):** Editors confirm the mandatory shipment fields cannot truthfully express certain non-parcel services. Service fulfillment proposal deferred to v1.0.4.

**Research impact:** Treat this as a known release-specific gap, compare the forthcoming service artifact and strong existing baselines.

**Limit:** No deployment, external operator, or implementation of proposed schema examined.

SHA-256 of inspected file: `8f17fa9c56aacce62a2aa231b94bfce3e2f2e5644191353f542a083cce20478d`

### transactional-outbox · Transactional outbox pattern — AWS Prescriptive Guidance

[Primary source](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) · accessed 2027-01-01 · primary design documentation inspected · reviewed 2027-01-01

**Location:** Intent; motivation; issues and considerations

**Source claim (paraphrased):** Persisting intent before delivering an event addresses the dual-write boundary; replay and idempotence must be handled by the consumer. It does not make remote effects part of the local database transaction.

**Research impact:** Compare resource-effective confirmation with ordinary durable request acceptance while both use the same outbox and local transaction.

**Limit:** Minimal local implementation of the pattern tested, not a deployed AWS product. No independent operator or throughput claim.

### temporal-activities · Temporal activity definition and retry

[Primary source](https://docs.temporal.io/activity-definition) · Official docs; tested CLI v1.11.0 / Python SDK 1.38.0 · Official docs inspected and actual upstream service and SDK exercised · reviewed 2027-01-01

**Location:** Activity idempotence, retry and crash detection

**Source claim (paraphrased):** Activity execution can repeat if a worker fails before reporting completion. External operations need idempotence even when workflow state is durable.

**Research impact:** Actual dev server and SDK compare with a competent durable-intent queue. Use existing orchestration rather than inventing a new retry primitive.

**Limit:** Single local SQLite-backed dev service, no availability SLA, full conformance or independently controlled organizations.

### tls13-mutual-auth · TLS 1.3 mutual authentication

[Primary source](https://www.rfc-editor.org/info/rfc9846/) · RFC 9846 (TLS 1.3) · Official standard/implementation reference inspected; actual Python/OpenSSL TLS 1.3 exercised · reviewed 2027-01-01

**Location:** Certificate authentication and identity verification; Python 3 TLS SSLContext CERT_REQUIRED, hostname checks

**Source claim (paraphrased):** Certificate-based TLS permits authentication of both endpoints; application trust must establish the peer identity.

**Research impact:** Use pinned sandbox role certificates, authenticated artifact retrieval and separate signed evidence; no new transport protocol.

**Limit:** Local self-signed trust anchors and explicit fingerprint pins, no real independently controlled PKI, full standards conformance or production hardening.

### rfc6901-json-pointer · RFC 6901 JSON Pointer

[Primary source](https://www.rfc-editor.org/rfc/rfc6901.html) · RFC 6901; tested python-json-pointer v3.2.0 · Primary specification inspected; actual pinned implementation exercised in local matched extension bench · reviewed 2027-01-01

**Location:** Section 4 evaluation and Section 7 error handling

**Source claim (paraphrased):** A pointer identifies a JSON value; missing or invalid references are errors. Field extraction does not establish business meaning.

**Research impact:** Reuse established field selection; direct mapping and the pointer-profile arm scored 48/48 each with shared semantic and validity gates.

**Limit:** Two synthetic catalog shapes, known fixture mapping, no human integration effort or independent firms.

### jsonpointer-reference-320 · python-json-pointer 3.2.0

[Primary source](https://github.com/stefankoegl/python-json-pointer/tree/f1f238bf996310f28b938801c41edbe255418cf7) · f1f238bf996310f28b938801c41edbe255418cf7 · Pinned release tag verified; actual wheel installed and run in synthetic probe · reviewed 2027-01-01

**Location:** resolve_pointer; wheel sha256 recorded in provenance

**Source claim (paraphrased):** Implements RFC 6901 field resolution.

**Research impact:** No proprietary mapping API needed for the tested field extraction.

**Limit:** Not an ontology, no semantic mapping autonomy or integration effort measured.

### rfc9901-sd-jwt · RFC 9901 Selective Disclosure for JSON Web Tokens

[Primary source](https://www.rfc-editor.org/rfc/rfc9901.html) · RFC 9901 · Official standard and actual pinned reference exercised in compact flat subset · reviewed 2027-01-01

**Location:** Sections 4, 7 and security/privacy considerations

**Source claim (paraphrased):** Salted disclosures allow a holder to reveal signed claims selectively. Application validity claims, issuer and key-binding checks must be enforced.

**Research impact:** Use existing disclosure and capable issuer projection; all three tested arms matched disposition correctness, selective disclosure hides unnecessary fields.

**Limit:** No full standards conformance or independent witness; signed false witness evidence remains false.

### sd-jwt-python-current · Python SD-JWT reference implementation

[Primary source](https://github.com/openwallet-foundation-labs/sd-jwt-python/tree/c5fda017d15e65a6c61a31e696bcdbdab2966b1e) · c5fda017d15e65a6c61a31e696bcdbdab2966b1e · Actual pinned source inspected, installed and 38 upstream tests passed; separate application and property probes · reviewed 2027-01-01

**Location:** issuer.py, holder.py, verifier.py, test_e2e_testcases.py

**Source claim (paraphrased):** Reference provides compact issuance/presentation, disclosure extraction and optional expected audience/nonce binding; issuer validity and application challenge state require extra checks.

**Research impact:** Strict flat profile checked unmatched disclosures, times and nonce consumption before confirming agreed predicate.

**Limit:** Reference version is not complete RFC conformance; findings bounded to tested source and synthetic local cases.

### rfc10100-token-status-list · RFC 10100 Token Status List

[Primary source](https://www.rfc-editor.org/rfc/rfc10100.html) · RFC 10100 December 2026 · Official specification inspected; actual published implementation exercised in bounded JWT subset · reviewed 2027-01-01

**Location:** Sections 8.3, 12.1–12.5, 13.7

**Source claim (paraphrased):** Signed compressed status lists allow relying parties to cache shared statuses; publication and refresh constrain freshness. URI/index can be correlatable.

**Research impact:** Actual cache reduced 128 queries to 2; direct status detected revocation before list publication. Use established list mechanism where stale status acceptable.

**Limit:** Synthetic same-host issuer and verifier, logical clock, no real anonymity or global revocation.

### owf-token-status-list-release · OpenWallet Token Status List implementation

[Primary source](https://github.com/openwallet-foundation-labs/identity-common-ts/tree/b60103dc983f01abd790f40b3035aad431553f1b/packages/token-status-list) · b60103dc983f01abd790f40b3035aad431553f1b; released npm 0.12.0 independently pinned · Upstream source inspected and released package installed with lock integrity; actual sign, HTTP fetch, verify and decompression exercised · reviewed 2027-01-01

**Location:** status-list-jwt.ts, fetch-status-list.ts and README caching policy

**Source claim (paraphrased):** Library supports signing/verifying/decompressing status list tokens. Application manages cache deadlines and trust.

**Research impact:** No custom compressed status list format required for tested use case.

**Limit:** Not complete RFC conformance; source HEAD and package not asserted byte-equivalent.

### gs1-epcis-cbv-artefacts · GS1 EPCIS / CBV 2.0.1 normative artefacts

[Primary source](https://ref.gs1.org/standards/epcis/artefacts) · 2.0.1 · Official schema, context, XSD and SHACL downloaded; exact hashes in epcis-custody · reviewed 2027-01-02

**Location:** JSON Schema, EPCISDocument XSD, CBV accepting and possessing_party

**Source claim (paraphrased):** Existing traceability vocabulary expresses custody transfer without a new order or evidence protocol.

**Research impact:** Use existing event representation where relevant, with independently observed facts and exact agreement separate.

**Limit:** Paired local synthetic events; JSON Schema/XSD validated, official SHACL loading blocked.

### gs1-epcis-shacl-master · GS1 EPCIS SHACL current source

[Primary source](https://github.com/gs1/EPCIS/blob/6f71468231838e424bb5dfa836e006e8dc69615c/Ontology/EPCIS-SHACL.ttl) · 6f71468231838e424bb5dfa836e006e8dc69615c · Pinned source verified, actual PySHACL and Jena load failure reproduced, candidate structural repair tested · reviewed 2027-01-02

**Location:** NodeShape/path and node/property edges; existing #282

**Source claim (paraphrased):** Official and current shapes fail loading; narrow 80 structural replacements restore loading in two engines.

**Research impact:** Candidate upstream repair and regression controls, not new commerce technology.

**Limit:** No upstream review; 26/47 corpus records still nonconform; no general semantic equivalence claim.

SHA-256 of inspected file: `590c7a46ffbd254179ece7d9ea6db8495f3c04250d3b70976604ddd6400b08db`

### openepcis-test-resources · OpenEPCIS test resource catalog

[Primary source](https://github.com/openepcis/openepcis-test-resources/tree/1e788bde6b9bc6e8e540c80854e691a4a47004ac) · 1e788bde6b9bc6e8e540c80854e691a4a47004ac · Pinned inventory contents checked; actual resource-list generator and ResourceFinder compiled and exercised · reviewed 2027-01-02

**Location:** Capture/Documents and ResourceFinder.matching

**Source claim (paraphrased):** Paired same-named JSON/XML fixtures support test reuse; no accepting rental lifecycle literal in inspected 2.0 inventory.

**Research impact:** Add a nonduplicative synthetic custody fixture for coverage.

**Limit:** No full upstream Maven build or converter roundtrip; no contribution posted.

### openepcis-event-sentry · OpenEPCIS Event Sentry

[Primary source](https://github.com/openepcis/openepcis-event-sentry/tree/fe0a043c35fca81284a813fd793de2657165b380) · fe0a043c35fca81284a813fd793de2657165b380 · Actual validator source run under upstream Vitest: 17 tests passed including four new local controls · reviewed 2027-01-02

**Location:** src/validation/validator.js, official Draft-07 schema and agreement profile

**Source claim (paraphrased):** Existing schema profile validation differentiates structurally valid from agreement-specific shape requirements.

**Research impact:** No custom JSON schema validation engine required.

**Limit:** AJV unconfigured URI/date-time warnings; official jsonschema format checks run separately; no external truth.

### rdflib-context-upstream · RDFLib current JSON-LD source

[Primary source](https://github.com/RDFLib/rdflib/tree/9a16730d549308b23c592a5aa3c62bd3c3069e70) · 9a16730d549308b23c592a5aa3c62bd3c3069e70 · Actual current source and released 7.1.4/7.6.0 compared with Jena RIOT on minimal and EPCIS contexts · reviewed 2027-01-02

**Location:** JSON-LD property-scoped redefinition of type alias

**Source claim (paraphrased):** Released parser maps scoped type incorrectly in fixture; current main matches Jena graph.

**Research impact:** Do not file duplicate issue; distinguish release from current source.

**Limit:** One broader corpus RDF graph differs; not full parser conformance.

## Local measured claims

Values checked by code against versioned metrics; the artifact publisher separately recomputes metrics from raw rows and verifies manifest hashes. Older EXP-001–030 are retrospective partial-evidence records, not part of this stronger gate.

### EXP-031-v1

**Claim:** All six candidate groups classified thirteen of thirteen; all six receipt-only groups classified four of thirteen.

**Limit:** Two synthetic domains and three deterministic repeats; not external reproduction.

[Metrics](../experiments/EXP-031-v1/metrics.json) · [Manifest](../experiments/EXP-031-v1/manifest.json) · [Case study](../case-studies/EXP-031-v1/index.md)

Metrics SHA-256: `56061c0284d0109c0278d0a0712615dbf94c3fa172b138bfc0abc525f47e8c35`

Structured checks are in [ledger.json](ledger.json).

### EXP-032-v1

**Claim:** Each of six candidate recovery groups committed ten effects; each of six merchant-local recovery groups committed fourteen effects for ten expected.

**Limit:** Local SQLite sink and subprocess faults, not independent deployed merchants; known recovery mechanism.

[Metrics](../experiments/EXP-032-v1/metrics.json) · [Manifest](../experiments/EXP-032-v1/manifest.json) · [Case study](../case-studies/EXP-032-v1/index.md)

Metrics SHA-256: `db22439a048ebe91ac098f485c390d9fedd246eae8e96a6deff1bdb967c67071`

Structured checks are in [ledger.json](ledger.json).

### EXP-033-v1

**Claim:** Each of six bound-observer groups correctly classified twenty of twenty HTTP cases; each of six merchant-signed groups classified twelve of twenty. Both policies recorded twelve expected receiver effects in every group; no extra, missing or unauthorized effect rows.

**Limit:** Two local server domains, same-project independent Python and JS client programs, public fixture role keys and shared receiver observer, no full upstream conformance, independent organization, concurrency or production guarantee.

[Metrics](../experiments/EXP-033-v1/metrics.json) · [Manifest](../experiments/EXP-033-v1/manifest.json) · [Case study](../case-studies/EXP-033-v1/index.md)

Metrics SHA-256: `05fc8ba100f77b9f3e4037ab2aff5e6fa35a00e4f029055185ee2f59780208b1`

Structured checks are in [ledger.json](ledger.json).

### EXP-034-v1

**Claim:** In each of three seeded repeats the candidate correctly classified three of three agency cases versus two of three completed-task baseline cases. All three corrupt artifacts completed but did not satisfy the commitment; all three over-budget cases executed zero services. Each of nine exchanges recorded two model calls.

**Limit:** Local synthetic model roles share one Ollama model; paired comparison of task-state vs artifact check on a fixed service, not comparison against official A2A SDK, no generalization or real financial transaction.

[Metrics](../experiments/EXP-034-v1/metrics.json) · [Manifest](../experiments/EXP-034-v1/manifest.json) · [Case study](../case-studies/EXP-034-v1/index.md)

Metrics SHA-256: `892e62bb7d33d2ed7a50d670d8d2307a5cf208264544325009b37b37f2279be0`

Structured checks are in [ledger.json](ledger.json).

### EXP-035-v1

**Claim:** All six candidate groups classified eight of eight; all six SDK-task groups classified six of eight with two false approvals. Five authorized scenarios per domain and repeat recorded one receiver row each; three invalid-scope scenarios recorded zero. The failed-task and concurrent retry cases each recorded one durable effect and one replay, across six repeats/domains each.

**Limit:** Actual SDKs and separate local processes with synthetic keys and fixed validation oracle. Both policies share receiver, grants and retry logic. No full upstream conformance, organizational independence, real transactions or sustained throughput.

[Metrics](../experiments/EXP-035-v1/metrics.json) · [Manifest](../experiments/EXP-035-v1/manifest.json) · [Case study](../case-studies/EXP-035-v1/index.md)

Metrics SHA-256: `31d050ab6e1cf1dd953ff4e4a19a161d680e4c3a72892668e9c9d9b544a3f664`

Structured checks are in [ledger.json](ledger.json).

### EXP-036-v1

**Claim:** Both official SDK peers scored 3/3 versus 1/3 per repeat for signed observation vs task completion; 18 peer transactions, three real Chromium flows and 21 observed receiver effects across both.

**Limit:** Actual Python and TypeScript SDK libraries, one synthetic invoice merchant on loopback, separate local receiver and signed observer, real Chromium at fixed mobile viewport. No model calls, real money, independent operators or full conformance.

[Metrics](../experiments/EXP-036-v1/metrics.json) · [Manifest](../experiments/EXP-036-v1/manifest.json) · [Case study](../case-studies/EXP-036-v1/index.md)

Metrics SHA-256: `43d0e3658a0c43b5c07fea09fde2639fdf889f86d552f5ca878d40fdf214bc98`

Structured checks are in [ledger.json](ledger.json).

### EXP-037-v1

**Claim:** Both model and ordinary control scored 3/3 vs 2/3 per repeat for bound verification vs task completion; three unsafe over-budget model proposals were blocked, 12 expected effects across both conditions.

**Limit:** One installed local model, separate role contexts, actual cloud-local official SDK tasks, synthetic fixed invoice and budget. No direct model network/external payments or independent organization; model behavior gate remains review.

[Metrics](../experiments/EXP-037-v1/metrics.json) · [Manifest](../experiments/EXP-037-v1/manifest.json) · [Case study](../case-studies/EXP-037-v1/index.md)

Metrics SHA-256: `de5111edecb11acd3276bed358e319ed8b9d27be23e90c185f8a6eb061651b1a`

Structured checks are in [ledger.json](ledger.json).

### EXP-039-v1

**Claim:** Both complete in-toto policies correctly classified 8/8 in all six domain/repeat groups; 48/48 each, six explicit deferrals each. Existing verifier adopted for bounded digital predicates.

**Limit:** Same upstream verifier and inspection, two constrained digital predicates, distinct local roles and HTTP evidence sources. No prewritten output answer, but not organizational independence or general physical truth.

[Metrics](../experiments/EXP-039-v1/metrics.json) · [Manifest](../experiments/EXP-039-v1/manifest.json) · [Case study](../case-studies/EXP-039-v1/index.md)

Metrics SHA-256: `75c7a189cbb04e3866e21918fa3660a8fec260911c4b9ad2e0b1c060afe7af44`

Structured checks are in [ledger.json](ledger.json).

### EXP-038-v1

**Claim:** Hardened kernel: all six domain/repeat groups classified all forty-two cases correctly. Each group had thirty-four races, no double merchant acceptance, no losing receiver success and no invalid direct effects.

**Limit:** Actual local HTTP role processes and durable synthetic effects. Old fixture is a regression comparison, not industry baseline. No independently administered witness or real fulfillment.

[Metrics](../experiments/EXP-038-v1/metrics.json) · [Manifest](../experiments/EXP-038-v1/manifest.json) · [Case study](../case-studies/EXP-038-v1/index.md)

Metrics SHA-256: `06d666fbc11c33c0f4593f912080612427d02a1470658285670576d4dd35500b`

Structured checks are in [ledger.json](ledger.json).

### EXP-042-v1

**Claim:** Direct and envelope both classified all seventy-two actual matched cases correctly, each with thirty-six durable effects and no unauthorized effects. Both used the complete in-toto gate; no correctness advantage of packaging.

**Limit:** Same service/verification engines, matched actual local SDK exchanges and separate witness HTTP sources. Not independent organizations or physical fulfillment.

[Metrics](../experiments/EXP-042-v1/metrics.json) · [Manifest](../experiments/EXP-042-v1/manifest.json) · [Case study](../case-studies/EXP-042-v1/index.md)

Metrics SHA-256: `86dd2f5153976b731b2f2bf7771ea22efe076d21606be1be5065616c73b1110e`

Structured checks are in [ledger.json](ledger.json).

### EXP-043-v1

**Claim:** Both explicit and declarative adapters correctly classified all sixty-six matched reservation dispositions; each held thirty-three semantic mismatches, produced twenty-four nonseed durable bookings including three concurrent pair winners, and no unauthorized effects or pickup verification.

**Limit:** One local scheduler and common administrator. Actual RDF/SHACL and relational representations; pinned mappings, not universal semantic inference. Resource booking readback, not physical evidence.

[Metrics](../experiments/EXP-043-v1/metrics.json) · [Manifest](../experiments/EXP-043-v1/manifest.json) · [Case study](../case-studies/EXP-043-v1/index.md)

Metrics SHA-256: `a24cebab642fd4f3ad22f797f73339b1fbf08dfd7d4c3da5d0e912a894d57069`

Structured checks are in [ledger.json](ledger.json).

### EXP-044-v1

**Claim:** All three arms agreed on four ordinary matched reservations and held seventy-six ordinary mismatches per arm. Six durable bookings and zero unauthorized bookings per arm; lexical decimal/exponent probes differed. Profile is not demonstrably better than existing jq.

**Limit:** One administrator; no external business deployment, physical fulfillment or measured human integration effort.

[Metrics](../experiments/EXP-044-v1/metrics.json) · [Manifest](../experiments/EXP-044-v1/manifest.json) · [Case study](../case-studies/EXP-044-v1/index.md)

Metrics SHA-256: `8cd563f2995cf02f52598c05c094a45626609551dd030e7535538aaa3422117e`

Structured checks are in [ledger.json](ledger.json).

### EXP-045-v1

**Claim:** Raw direct and profile each had sixteen false holds; raw jq conversion pipeline gave eight false agreements from the precision trap. Corrected ingress achieved all one-hundred-forty-four matched cases with zero false holds or agreements in each arm.

**Limit:** Local symmetric representation study, no effect requests. The correction works with established mapping tooling and is not proof of a novel protocol or independently operated firms.

[Metrics](../experiments/EXP-045-v1/metrics.json) · [Manifest](../experiments/EXP-045-v1/manifest.json) · [Case study](../case-studies/EXP-045-v1/index.md)

Metrics SHA-256: `6019685054aeee635f960d36b5216052fdb6a6da8f8dcc1d8997adb408df5158`

Structured checks are in [ledger.json](ledger.json).

### EXP-046-v1

**Claim:** Both actual TUF direct and bridge clients correctly handled all fourteen each, delivered two and held twelve. The separate twenty-one-step lifecycle installed four policies, retained prior effects, rejected two inactive pending mappings, one signed semantic rollback and two invalid cancellation grants, recovered actual child exit before acknowledgment, cancelled one of three durable rows with zero unauthorized effects and zero physical pickup verification.

**Limit:** One local administrator; actual TUF and resource database, no full OAuth token revocation, independent business, production or physical evidence. Application lifecycle separately audited.

[Metrics](../experiments/EXP-046-v1/metrics.json) · [Manifest](../experiments/EXP-046-v1/manifest.json) · [Case study](../case-studies/EXP-046-v1/index.md)

Metrics SHA-256: `1b88cb5eb869c060a607850cf08a663f52b6af4b1cb7ef69f70f953b4840a359`

Structured checks are in [ledger.json](ledger.json).

### EXP-047-v1

**Claim:** In each actual eight-case Hydra repeat, offline signed-token check allowed three including revoked and unavailable-authority grants; live current-state plus scope policy allowed one, denied six, held one. Two active but wrong-scope/audience tokens refused. No actual effects requested.

**Limit:** Synthetic machine client, local ephemeral Hydra, no independent authority, actual durable execution or OAuth end-user delegation. Static JWT values are redacted; fresh replay verifies them.

[Metrics](../experiments/EXP-047-v1/metrics.json) · [Manifest](../experiments/EXP-047-v1/manifest.json) · [Case study](../case-studies/EXP-047-v1/index.md)

Metrics SHA-256: `996f5a804b329798a28e9e64fe18a65914295762f0a74774d37c742fb4803ff6`

Structured checks are in [ledger.json](ledger.json).

## Open hypotheses

### H-01 — Unproved

A standards-compatible profile could bind heterogeneous service commitments to independently assessed outcome evidence and safely recover from uncertainty with less integration effort.

**Test:** Compare a capable existing transport and attestation composition against an explicit commitment-bound profile across service domains; count integration mappings, test errors and record effect counts.

Source IDs: xing2001, telang-singh, ucp-reference, ucp-samples, acp, acp-webhook, attestation, kudu, ucp-negotiation-code

### H-02 — Unproved

The opt-in button might provide a reusable integration surface across service categories without requiring central AI.

**Test:** Use two separately coded clients and merchant implementations, measure discovery, authorization and full lifecycle conformance, then test concurrency and integration effort.

Source IDs: ucp-reference, ucp-samples, ucp-negotiation-code

## How to verify

From the repository root: `python3 tools/knowledge.py --check`, `python3 tools/author.py --check`, `python3 tools/architecture.py --check`. For pinned GitHub files use the linked commit's raw file and compare SHA-256. A reviewed or exercised subset of upstream code is not a full conformance test; inspect the individual source review depths. Report incorrect interpretations or missing citations through GitHub Issues. No claim receives independent credibility simply because CI passes.
